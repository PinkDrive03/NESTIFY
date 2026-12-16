mod controller;
mod model;
mod proposals;
use anyhow::Result;
use controller::{Deadline, Flags};
use jagua_rs::{
    Instant,
    geometry::DTransformation,
    io::import::Importer,
    probs::spp::entities::{SPPlacement, SPProblem, SPSolution},
};
use model::*;
use rand::{RngExt, SeedableRng, rngs::Xoshiro256PlusPlus};
use serde_json::json;
use sparrow::{
    config::DEFAULT_SPARROW_CONFIG,
    eval::{lbf_evaluator::LBFEvaluator, sample_eval::SampleEval},
    optimizer::{self, separator::Separator},
    sample::search::search_placement,
    util::{
        listener::{OptimizationPhase, ReportType, SeparationProgress, SolutionListener},
        terminator::Terminator,
    },
};
use std::{sync::Arc, time::Duration};

struct Listener {
    start: Instant,
    last: Instant,
}
fn telemetry(portfolio: &proposals::Portfolio, start: Instant, partial: bool) {
    let (searches, evals, secs) = sparrow::augmentation::telemetry();
    emit(
        json!({"type":"telemetry","partial":partial,"snapshot_elapsed":start.elapsed().as_secs_f64(),
        "native_searches":searches,"sample_evaluations":evals,"sample_search_seconds":secs,
        "sample_evaluations_per_second":if secs>0.{evals as f64/secs}else{0.},"portfolio":portfolio.telemetry()}),
    );
}
fn warm_problem(
    inst: jagua_rs::probs::spp::entities::SPInstance,
    poses: &[Pose],
    width: f64,
    native: Option<&SPSolution>,
) -> Result<SPProblem> {
    if let Some(snapshot) = native {
        let mut p = SPProblem::new(inst)?;
        p.restore(snapshot);
        p.change_strip_width(width as f32)?;
        Ok(p)
    } else {
        from_poses(inst, poses, width, SEARCH_GAP)
    }
}
impl SolutionListener for Listener {
    fn report(&mut self, _: ReportType, _: &SPSolution) {}
    fn report_phase(&mut self, p: OptimizationPhase) {
        emit(
            json!({"type":"progress","phase":format!("{p:?}").to_lowercase(),"elapsed":self.start.elapsed().as_secs_f64()}),
        );
    }
    fn report_separation_progress(&mut self, p: SeparationProgress) {
        if self.last.elapsed().as_secs_f64() > 0.5 {
            self.last = Instant::now();
            emit(
                json!({"type":"progress","phase":"separation","loss":p.min_loss,"iteration":p.iteration,"intermediate_valid":false}),
            );
        }
    }
}
fn insert(p: &mut SPProblem, i: usize, rng: &mut Xoshiro256PlusPlus) {
    let item = p.instance().item(i);
    let ev = LBFEvaluator::new(p.layout(), item);
    let dt = match search_placement(
        p.layout(),
        item,
        None,
        ev,
        DEFAULT_SPARROW_CONFIG
            .expl_cfg
            .separator_config
            .sample_config,
        rng,
    )
    .0
    {
        Some((dt, SampleEval::Clear { .. })) => dt,
        _ => {
            let b = p.layout().container().outer_cd().bbox();
            DTransformation::new(
                rng.random_range(0.0..std::f32::consts::TAU),
                (
                    rng.random_range(b.x_min..b.x_max),
                    rng.random_range(b.y_min..b.y_max),
                ),
            )
        }
    };
    p.place_item(SPPlacement {
        item_idx: i,
        d_transf: dt,
    });
}
fn region(sep: &mut Separator, rng: &mut Xoshiro256PlusPlus) {
    // Loss-selected region, independent moves, Metropolis acceptance. Search states
    // may be infeasible/worse; the validated external archive is never overwritten.
    let center = sep
        .prob
        .layout()
        .placed_items()
        .keys()
        .max_by(|&a, &b| sep.ct.get_loss(a).total_cmp(&sep.ct.get_loss(b)));
    let Some(k) = center else { return };
    let c = sep.prob.layout().placed_items()[k].d_transf().translation();
    let mut near: Vec<_> = sep
        .prob
        .layout()
        .placed_items()
        .iter()
        .map(|(k, p)| {
            let t = p.d_transf().translation();
            ((t.0 - c.0).hypot(t.1 - c.1), k)
        })
        .collect();
    near.sort_by(|a, b| a.0.total_cmp(&b.0));
    for (_, k) in near.into_iter().take(8) {
        let before = sep.ct.get_total_loss();
        let dt = sep.prob.layout().placed_items()[k].d_transf();
        let (x, y) = dt.translation();
        let moved = sep.move_item(
            k,
            DTransformation::new(
                dt.rotation() + rng.random_range(-0.2..0.2),
                (
                    x + rng.random_range(-40.0..40.0),
                    y + rng.random_range(-40.0..40.0),
                ),
            ),
        );
        let after = sep.ct.get_total_loss();
        let temp = before.max(1.) * 0.03;
        if after > before && rng.random::<f32>() > ((before - after) / temp).exp() {
            sep.move_item(moved, dt);
        }
    }
}
fn main() -> Result<()> {
    let args: Vec<_> = std::env::args().collect();
    let input = read(&args[1])?;
    let seconds: f64 = args.get(2).map(|s| s.parse()).transpose()?.unwrap_or(10.);
    let seed: u64 = args.get(3).map(|s| s.parse()).transpose()?.unwrap_or(42);
    let flags = Flags::parse(args.get(4).map(String::as_str).unwrap_or(""));
    let ack = args.iter().any(|s| s == "--ack");
    let start = Instant::now();
    let global = start + Duration::from_secs_f64(seconds.clamp(0.01, 119.));
    let mut term = Deadline::until(global);
    let mut rng = Xoshiro256PlusPlus::seed_from_u64(seed);
    let cfg = DEFAULT_SPARROW_CONFIG;
    let importer = Importer::new(
        cfg.cde_config,
        cfg.poly_simpl_tolerance,
        cfg.narrow_concavity_cutoff_ratio,
    );
    let proto = import(&input, &importer)?;
    let width = input.L + 2. * SEARCH_GAP;
    let upper = upper(&input);
    let mut best = vec![];
    let mut native_best: Option<SPSolution> = None;
    let mut n = 0;
    // Original f64 bounding-box fallback also covers exact border fits that an
    // inflated f32 surrogate cannot represent. It consumes the SAME deadline.
    let shelf = shelves(
        &input,
        upper,
        std::time::Instant::now() + Duration::from_millis(40),
    );
    if !shelf.is_empty() && publish(&input, &shelf, start.elapsed().as_secs_f64(), ack) {
        n = shelf.len() / per_set(&input);
        best = shelf;
    }
    let portfolio = Arc::new(proposals::Portfolio::new(flags, seed, input.pieces.len()));
    sparrow::augmentation::install(Some(portfolio.clone()));
    let mut listener = Listener {
        start,
        last: Instant::now(),
    };
    let mut failures = 0usize;
    while n < upper && Instant::now() < global {
        term.local = global;
        let inst = instance(&proto, n + 1, width);
        let mut prob = warm_problem(
            inst,
            &best,
            width,
            if flags.snapshot {
                native_best.as_ref()
            } else {
                None
            },
        )?;
        let target: Vec<_> = input.pieces.iter().map(|p| p.quantity * (n + 1)).collect();
        portfolio.update(prob.layout(), target.clone(), None);
        for i in 0..input.pieces.len() {
            for _ in 0..input.pieces[i].quantity {
                if term.kill() {
                    break;
                }
                insert(&mut prob, i, &mut rng);
            }
        }
        if term.kill() {
            break;
        }
        let mut sc = cfg.expl_cfg.separator_config;
        sc.n_workers = 1; // Same native samples, GLS limits and continuous descent.
        let mut sep = Separator::new(prob, Xoshiro256PlusPlus::seed_from_u64(rng.random()), sc);
        let attempt = (0.6 + failures as f64 * 0.6).min(6.);
        term.local = (Instant::now() + Duration::from_secs_f64(attempt)).min(global);
        emit(json!({"type":"progress","phase":"exploration","target_sets":n+1}));
        let (sol, ct) = sep.separate(&term, &mut listener);
        sep.rollback(&sol, Some(&ct));
        if sep.ct.get_total_loss() == 0.0 {
            let candidate = poses(&sol, SEARCH_GAP);
            if publish(&input, &candidate, start.elapsed().as_secs_f64(), ack) {
                best = candidate;
                if flags.snapshot {
                    native_best = Some(sol.clone());
                }
                n += 1;
                failures = 0;
                telemetry(&portfolio, start, true);
                continue;
            }
        }
        failures += 1;
        let bottleneck = sep
            .prob
            .layout()
            .placed_items()
            .keys()
            .max_by(|&a, &b| sep.ct.get_loss(a).total_cmp(&sep.ct.get_loss(b)))
            .map(|k| sep.prob.layout().placed_items()[k].item().idx());
        portfolio.update(sep.prob.layout(), target, bottleneck);
        if flags.region && Instant::now() < global {
            emit(json!({"type":"progress","phase":"repair"}));
            region(&mut sep, &mut rng);
            term.local = (Instant::now() + Duration::from_secs_f64(0.6)).min(global);
            let (sol, ct) = sep.separate(&term, &mut listener);
            sep.rollback(&sol, Some(&ct));
            if sep.ct.get_total_loss() == 0.0 {
                let c = poses(&sol, SEARCH_GAP);
                if publish(&input, &c, start.elapsed().as_secs_f64(), ack) {
                    best = c;
                    if flags.snapshot {
                        native_best = Some(sol.clone());
                    }
                    n += 1;
                    failures = 0;
                    telemetry(&portfolio, start, true);
                    continue;
                }
            }
        }
        // Preserve full native exploration AND compression on the exact current
        // demand (not the area-upper-bound instance). A feasible warm start lets
        // the native solution pool explore infeasible states without losing n.
        term.local = global;
        telemetry(&portfolio, start, true);
        if n > 0 && !term.kill() {
            let inst = instance(&proto, n, width);
            let warm = match native_best.as_ref().filter(|_| flags.snapshot) {
                Some(snapshot) => snapshot.clone(),
                None => from_poses(inst.clone(), &best, width, SEARCH_GAP)?.save(),
            };
            let time = (global - Instant::now())
                .as_secs_f64()
                .min(1.5 + failures as f64 * 0.3)
                .max(0.001);
            let mut ex = cfg.expl_cfg;
            ex.separator_config.n_workers = 1;
            ex.time_limit = Duration::from_secs_f64(time * 0.65);
            let mut co = cfg.cmpr_cfg;
            co.separator_config.n_workers = 1;
            co.time_limit = Duration::from_secs_f64(time * 0.35);
            if let Ok(sol) = optimizer::optimize(
                inst,
                Xoshiro256PlusPlus::seed_from_u64(rng.random()),
                &mut listener,
                &mut term,
                &ex,
                &co,
                Some(&warm),
            ) {
                let c = poses(&sol, SEARCH_GAP);
                if publish(&input, &c, start.elapsed().as_secs_f64(), ack) {
                    best = c;
                    if flags.snapshot {
                        native_best = Some(sol.clone());
                    }
                }
            }
        }
        term.local = global;
    }
    sparrow::augmentation::install(None);
    let (searches, evals, secs) = sparrow::augmentation::telemetry();
    emit(
        json!({"type":"telemetry","native_searches":searches,"sample_evaluations":evals,"sample_search_seconds":secs,"sample_evaluations_per_second":if secs>0.{evals as f64/secs}else{0.},"portfolio":portfolio.telemetry(),"flags":format!("{flags:?}")}),
    );
    emit(json!({"type":"done","sets":n,"elapsed":start.elapsed().as_secs_f64()}));
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn disabled_portfolio_preserves_native_samples_and_rng() {
        let input:Input=serde_json::from_value(json!({"L":100,"W":100,"pieces":[{"id":"a","quantity":1,"vertices":[[0,0],[10,0],[10,20],[0,20]]}]})).unwrap();
        let c = DEFAULT_SPARROW_CONFIG;
        let importer = Importer::new(c.cde_config, None, None);
        let proto = import(&input, &importer).unwrap();
        let p = SPProblem::new(instance(&proto, 1, 102.04)).unwrap();
        let item = p.instance().item(0);
        let mut a = Xoshiro256PlusPlus::seed_from_u64(123);
        let mut b = a.clone();
        sparrow::augmentation::install(None);
        let plain = search_placement(
            p.layout(),
            item,
            None,
            LBFEvaluator::new(p.layout(), item),
            c.expl_cfg.separator_config.sample_config,
            &mut a,
        );
        sparrow::augmentation::install(Some(Arc::new(proposals::Portfolio::new(
            Flags::default(),
            123,
            1,
        ))));
        let off = search_placement(
            p.layout(),
            item,
            None,
            LBFEvaluator::new(p.layout(), item),
            c.expl_cfg.separator_config.sample_config,
            &mut b,
        );
        sparrow::augmentation::install(None);
        assert_eq!(format!("{plain:?}"), format!("{off:?}"));
        assert_eq!(a.random::<u64>(), b.random::<u64>());
    }
    #[test]
    fn snapshot_restore_preserves_native_pose_and_remaining_target_demand() {
        let input:Input=serde_json::from_value(json!({"L":100,"W":100,"pieces":[{"id":"a","quantity":2,"vertices":[[0,0],[10,0],[10,20],[0,20]]}]})).unwrap();
        let c = DEFAULT_SPARROW_CONFIG;
        let importer = Importer::new(c.cde_config, None, None);
        let proto = import(&input, &importer).unwrap();
        let original = from_poses(
            instance(&proto, 1, 102.04),
            &[
                Pose {
                    item: 0,
                    angle: 0.317,
                    x: 30.,
                    y: 30.,
                },
                Pose {
                    item: 0,
                    angle: 0.619,
                    x: 65.,
                    y: 50.,
                },
            ],
            102.04,
            SEARCH_GAP,
        )
        .unwrap();
        let snapshot = original.save();
        let restored =
            warm_problem(instance(&proto, 2, 102.04), &[], 102.04, Some(&snapshot)).unwrap();
        assert_eq!(restored.item_demand_qtys(), &[2]);
        let a: Vec<_> = original
            .layout()
            .placed_items()
            .values()
            .map(|p| format!("{:?}", p.d_transf()))
            .collect();
        let b: Vec<_> = restored
            .layout()
            .placed_items()
            .values()
            .map(|p| format!("{:?}", p.d_transf()))
            .collect();
        assert_eq!(a, b);
    }
}
