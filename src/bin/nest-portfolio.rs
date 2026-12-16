//! Candidate engine: parallel portfolio of set-incremental Sparrow separators that share the incumbent.
//! Same CLI/JSON-lines protocol as the B2 adapter (src/main.rs): `engine input.json budget seed [--key=value]`.
//! Each worker takes the shared incumbent with n complete sets, adds one set (in free space or in a temporary
//! strip extension that is shrunk back to L), and publishes n+1 as soon as it is collision free.
use anyhow::{Context, Result};
use jagua_rs::collision_detection::hazards::filter::NoFilter;
use jagua_rs::geometry::{geo_traits::TransformableFrom, DTransformation};
use jagua_rs::io::import::Importer;
use jagua_rs::probs::spp::{entities::{SPInstance, SPPlacement, SPProblem, SPSolution}, io::import_instance};
use jagua_rs::Instant;
use rand::{rngs::Xoshiro256PlusPlus, RngExt, SeedableRng};
use serde::Deserialize;
use serde_json::{json, Value};
use sparrow::{config::DEFAULT_SPARROW_CONFIG, eval::{lbf_evaluator::LBFEvaluator, sample_eval::SampleEval},
    optimizer::separator::{Separator, SeparatorConfig},
    sample::{search::{search_placement, SampleConfig}, uniform_sampler::UniformBBoxSampler},
    util::{listener::{ReportType, SolutionListener}, terminator::Terminator}};
use std::io::{self, Write};
use std::sync::{atomic::{AtomicUsize, Ordering}, Arc, Mutex};
use std::time::Duration;

#[derive(Clone, Deserialize)]
struct Piece { id: String, quantity: usize, vertices: Option<Vec<[f64; 2]>>, radius: Option<f64> }
#[derive(Deserialize)]
#[allow(non_snake_case)]
struct Input { L: f64, W: f64, pieces: Vec<Piece> }

#[derive(Clone, Copy)]
enum Rot { Cont, D2, D4 }

#[derive(Clone, Copy)]
struct Cfg { rot: Rot, ext: f32, shrink: f32 }

#[derive(Clone)]
struct Incumbent { n: usize, width: f32, items: Vec<(usize, DTransformation)> }

struct Shared { best: Mutex<Incumbent>, n: AtomicUsize, since: Mutex<Instant>, start: Instant, end: Instant, upper: usize }

struct Term<'a> { shared: &'a Shared, slice_end: Instant, target: usize }
impl Terminator for Term<'_> {
    fn kill(&self) -> bool { Instant::now() >= self.slice_end || self.shared.n.load(Ordering::Relaxed) >= self.target }
    fn new_timeout(&mut self, t: Duration) { self.slice_end = (Instant::now() + t).min(self.shared.end); }
    fn timeout_at(&self) -> Option<Instant> { Some(self.slice_end) }
}

const CYCLE_STEP: usize = 1;
struct Silent;
impl SolutionListener for Silent { fn report(&mut self, _: ReportType, _: &SPSolution) {} }

fn emit(v: Value) { let mut o = io::stdout().lock(); let _ = writeln!(o, "{v}"); let _ = o.flush(); }

fn area(p: &Piece) -> f64 {
    if let Some(r) = p.radius { return std::f64::consts::PI * r * r; }
    let v = p.vertices.as_ref().unwrap();
    (0..v.len()).map(|i| v[i][0] * v[(i + 1) % v.len()][1] - v[i][1] * v[(i + 1) % v.len()][0]).sum::<f64>().abs() / 2.0
}

fn build_instance(input: &Input, upper: usize, rot: Rot, sep: f32, tol: Option<f32>) -> Result<SPInstance> {
    let rotation = match rot {
        Rot::Cont => json!({"mode":"continuous"}),
        Rot::D2 => json!({"mode":"discrete","angles":[0.0,180.0]}),
        Rot::D4 => json!({"mode":"discrete","angles":[0.0,90.0,180.0,270.0]}),
    };
    let items: Vec<_> = input.pieces.iter().enumerate().map(|(i, p)| {
        let vs = if let Some(r) = p.radius {
            // Circumscribed 96-gon, never inscribed. The circle stays analytic at export.
            let r = r / (std::f64::consts::PI / 96.).cos() + 0.003;
            (0..96).map(|i| { let a = i as f64 * std::f64::consts::TAU / 96.; [r * a.cos(), r * a.sin()] }).collect()
        } else { p.vertices.as_ref().unwrap().clone() };
        json!({"id":i,"demand":p.quantity*upper.max(1),"orientation":{"rotation":rotation},"shape":{"type":"simple_polygon","data":vs}})
    }).collect();
    let ext = serde_json::from_value(json!({"name":"nest-portfolio","strip_height":input.W,"min_item_separation":sep,"items":items}))?;
    import_instance(&Importer::new(DEFAULT_SPARROW_CONFIG.cde_config, tol, None), &ext)
}

/// Placements rebuilt in f64 from the original vertices.
fn export(input: &Input, inst: &SPInstance, items: &[(usize, DTransformation)]) -> Value {
    let mut counts = vec![0usize; input.pieces.len()];
    let out: Vec<_> = items.iter().map(|&(idx, dt)| {
        let p = &input.pieces[idx];
        let a = dt.rotation() as f64;
        let (s, c) = a.sin_cos();
        let pre = inst.item(idx).shape_orig().pre_transform.translation();
        let tr = dt.translation();
        let x = tr.0 as f64 + c * pre.0 as f64 - s * pre.1 as f64;
        let y = tr.1 as f64 + s * pre.0 as f64 + c * pre.1 as f64;
        let set = counts[idx] / p.quantity + 1;
        counts[idx] += 1;
        if p.radius.is_some() {
            json!({"set_id":set,"piece_id":p.id,"center":[x,y]})
        } else {
            let v: Vec<_> = p.vertices.as_ref().unwrap().iter().map(|[px, py]| [x + c * px - s * py, y + s * px + c * py]).collect();
            json!({"set_id":set,"piece_id":p.id,"vertices":v})
        }
    }).collect();
    json!({"placements":out})
}

/// Publish a collision-free separator layout with n sets.
fn publish(shared: &Shared, input: &Input, inst: &SPInstance, sep: &Separator, n: usize, cfg: Cfg) {
    let placed = sep.prob.layout().placed_items();
    let width = placed.values().map(|pi| pi.shape().bbox().x_max).fold(0.0f32, f32::max);
    let items: Items = placed.values().map(|pi| (pi.item().idx(), pi.d_transf())).collect();
    let rot = match cfg.rot { Rot::Cont => "cont", Rot::D2 => "d2", Rot::D4 => "d4" };
    offer(shared, input, inst, items, width, n, format!("{rot}/ext{}", cfg.ext));
}

type Items = Vec<(usize, DTransformation)>;

fn collision_free_at(empty: &SPProblem, items: &[(usize, DTransformation)]) -> bool {
    let mut p = empty.clone();
    for &(i, dt) in items {
        {
            let layout = p.layout();
            let mut buf = p.instance().item(i).shape_cd().as_ref().clone();
            buf.transform_from(&p.instance().item(i).shape_cd(), &dt.compose());
            if layout.cde().detect_poly_collision(&buf, &NoFilter) { return false; }
        }
        p.place_item(SPPlacement { item_idx: i, d_transf: dt });
    }
    true
}

/// Repeat a block of k sets along the fabric. Every copy is either translated or turned by 180 degrees,
/// then pushed left against its predecessor; turned copies let jagged block edges interlock.
fn tile(empty: &SPProblem, block: &Items, x_min: f32, x_max: f32, cy: f32, limit: f32, flip: bool) -> (Items, usize, f32) {
    let w = x_max - x_min;
    let cx = (x_max + x_min) * 0.5;
    let turned: Items = block.iter().map(|&(i, dt)| {
        let (tx, ty) = dt.translation();
        (i, DTransformation::new(dt.rotation() + std::f32::consts::PI, (2.0 * cx - tx, 2.0 * cy - ty)))
    }).collect();
    let shift = |items: &Items, dx: f32| -> Items { items.iter().map(|&(i, dt)| {
        let (tx, ty) = dt.translation();
        (i, DTransformation::new(dt.rotation(), (tx + dx, ty)))
    }).collect() };
    let mut out = block.clone();
    let mut prev = block.clone();
    let (mut copies, mut right, mut prev_offset) = (1usize, x_max, 0.0f32);
    // Minimal advance for each of the two alternating joints, found once by bisection.
    let mut steps = [None::<f32>; 2];
    loop {
        let odd = copies % 2 == 1;
        let shape = if flip && odd { &turned } else { block };
        let joint = if flip && !odd { 1 } else { 0 };
        let step = *steps[joint].get_or_insert_with(|| {
            let (mut lo, mut hi) = (w * 0.75, w + 0.002);
            for _ in 0..9 {
                let mid = (lo + hi) * 0.5;
                let mut both = prev.clone();
                both.extend(shift(shape, prev_offset + mid));
                if collision_free_at(empty, &both) { hi = mid; } else { lo = mid; }
            }
            hi
        });
        let offset = prev_offset + step;
        if x_max + offset > limit { break; }
        prev = shift(shape, offset);
        out.extend(prev.iter().copied());
        prev_offset = offset;
        right = x_max + offset;
        copies += 1;
    }
    (out, copies, right)
}

/// Optimise a small strip holding k sets as densely as possible and publish its periodic repetition.
#[allow(clippy::too_many_arguments)]
fn block_worker(shared: Arc<Shared>, input: Arc<Input>, inst: SPInstance, first: usize, seed: u64, sample: SampleConfig, patience: f32, fill: f64) {
    let mut rng = Xoshiro256PlusPlus::seed_from_u64(seed);
    let l = input.L as f32;
    let areas: Vec<f64> = input.pieces.iter().map(area).collect();
    let set_area: f64 = input.pieces.iter().zip(&areas).map(|(p, a)| a * p.quantity as f64).sum();
    let mut order: Vec<usize> = (0..input.pieces.len()).collect();
    order.sort_by(|&a, &b| areas[b].total_cmp(&areas[a]));
    let mut sorted = areas.clone();
    sorted.sort_by(f64::total_cmp);
    let large: Vec<bool> = areas.iter().map(|&a| a >= sorted[(sorted.len() * 3) / 5]).collect();
    let mut at_l = SPProblem::new(inst.clone()).unwrap();
    at_l.change_strip_width(l).unwrap();
    const CYCLE: [usize; 10] = [2, 4, 1, 6, 3, 8, 5, 10, 7, 12];
    let mut round = 0usize;
    while Instant::now() < shared.end {
    let k = CYCLE[(first + round) % CYCLE.len()].min(shared.upper.max(1));
    round += 1;
    let mut width = ((k as f64 * set_area / input.W) / fill) as f32;
    let mut prob = SPProblem::new(inst.clone()).unwrap();
    prob.change_strip_width(width).unwrap();
    for _ in 0..k {
        for &i in &order {
            for _ in 0..input.pieces[i].quantity {
                let mut tries = 0;
                loop {
                    let found = {
                        let layout = prob.layout();
                        let item = inst.item(i);
                        search_placement(layout, item, None, LBFEvaluator::new(layout, item), sample, &mut rng).0
                    };
                    if let Some((dt, SampleEval::Clear { .. })) = found {
                        prob.place_item(SPPlacement { item_idx: i, d_transf: dt });
                        break;
                    }
                    width *= 1.15;
                    prob.change_strip_width(width).unwrap();
                    tries += 1;
                    if tries > 60 { return; }
                }
            }
        }
    }
    let sep_cfg = SeparatorConfig { iter_no_imprv_limit: 100, strike_limit: 3, n_workers: 1,
        log_level: DEFAULT_SPARROW_CONFIG.expl_cfg.separator_config.log_level, sample_config: sample };
    let mut sep = Separator::new(prob, Xoshiro256PlusPlus::seed_from_u64(rng.random()), sep_cfg);
    let mut term = Term { shared: &shared, slice_end: shared.end, target: usize::MAX };
    let mut pool: Vec<(SPSolution, f32)> = vec![];
    let mut step = 0.02f32;
    let mut feasible_width = f32::INFINITY;
    let mut improved = Instant::now();
    while Instant::now() < shared.end && improved.elapsed().as_secs_f32() < patience * (1.0 + k as f32 * 0.25) {
        let (sol, ct) = sep.separate(&term, &mut Silent);
        let loss = ct.get_total_loss();
        sep.rollback(&sol, Some(&ct));
        if loss == 0.0 && sep.prob.layout().is_collision_free() {
            let placed = sep.prob.layout().placed_items();
            let x_min = placed.values().map(|pi| pi.shape().bbox().x_min).fold(f32::INFINITY, f32::min);
            let x_max = placed.values().map(|pi| pi.shape().bbox().x_max).fold(0.0f32, f32::max);
            let used = x_max - x_min;
            if used < feasible_width {
                if used < feasible_width * 0.997 { improved = Instant::now(); }
                feasible_width = used;
                // Only worth building if the repetition can reach at least the incumbent count.
                let optimistic = ((l / (used * 0.93)) as usize) * k;
                if optimistic > shared.n.load(Ordering::Relaxed) {
                    let block: Items = placed.values().map(|pi| (pi.item().idx(), pi.d_transf())).collect();
                    // The strip is inset symmetrically, so the right limit mirrors the block's left margin.
                    let inset = x_min.max(0.0);
                    let cy = input.W as f32 * 0.5;
                    for flip in [false, true] {
                        let (items, copies, right) = tile(&at_l, &block, x_min, x_max, cy, l - inset, flip);
                        let n = (copies * k).min(shared.upper);
                        if right <= l - inset && n > shared.n.load(Ordering::Relaxed) && n == copies * k
                            && collision_free_at(&at_l, &items) {
                            offer(&shared, &input, &inst, items, right, n, format!("block{k}{}", if flip { "-turn" } else { "" }));
                        }
                    }
                }
            }
            let w = sep.prob.strip_width();
            let next = (x_max.min(w)) * (1.0 - step);
            let at = rng.random_range(0.0..next);
            if sep.change_strip_width(next, Some(at)).is_err() { break; }
            pool.clear();
        } else {
            if term.kill() { break; }
            let at = pool.partition_point(|(_, o)| *o < loss);
            pool.insert(at, (sol, loss));
            pool.truncate(8);
            if pool.len() >= 3 { step = (step * 0.8).max(0.001); }
            let r: f32 = rng.random_range(0.0f32..1.0);
            let pick = ((r * r) * pool.len() as f32) as usize;
            let chosen = pool[pick.min(pool.len() - 1)].0.clone();
            sep.prob.restore(&chosen);
            let w = sep.prob.strip_width();
            sep.change_strip_width(w, Some(f32::MAX)).unwrap();
            disrupt(&mut sep, &large, &mut rng);
        }
        term.slice_end = shared.end;
    }
    }
}

/// Make a layout the incumbent if it has more sets, or the same number in a narrower strip.
fn offer(shared: &Shared, input: &Input, inst: &SPInstance, items: Items, width: f32, n: usize, operator: String) {
    let mut best = shared.best.lock().unwrap();
    if n < best.n || (n == best.n && width >= best.width - 1.0) { return; }
    let more = n > best.n;
    *best = Incumbent { n, width, items };
    shared.n.store(n, Ordering::Relaxed);
    if more {
        *shared.since.lock().unwrap() = Instant::now();
        emit(json!({"type":"candidate","phase":"validation","target_sets":n,"elapsed":shared.start.elapsed().as_secs_f64(),
            "operator":operator,"solution":export(input, inst, &best.items)}));
    }
}

/// Swap the positions of two large items of different types to leave a local minimum.
fn disrupt(sep: &mut Separator, large: &[bool], rng: &mut Xoshiro256PlusPlus) {
    let keys: Vec<_> = sep.prob.layout().placed_items().iter().filter(|(_, pi)| large[pi.item().idx()]).map(|(k, pi)| (k, pi.item().idx())).collect();
    if keys.len() < 2 { return; }
    let (a, ia) = keys[rng.random_range(0..keys.len())];
    let others: Vec<_> = keys.iter().filter(|(_, i)| *i != ia).collect();
    if others.is_empty() { return; }
    let b = others[rng.random_range(0..others.len())].0;
    let (da, db) = (sep.prob.layout().placed_items()[a].d_transf(), sep.prob.layout().placed_items()[b].d_transf());
    sep.move_item(a, DTransformation::new(da.rotation(), db.translation()));
    sep.move_item(b, DTransformation::new(db.rotation(), da.translation()));
}

#[allow(clippy::too_many_arguments)]
fn worker(shared: Arc<Shared>, input: Arc<Input>, inst: SPInstance, cfg: Cfg, seed: u64, sample: SampleConfig, iters: usize, strikes: usize) {
    let mut rng = Xoshiro256PlusPlus::seed_from_u64(seed);
    let l = input.L as f32;
    let areas: Vec<f64> = input.pieces.iter().map(area).collect();
    let mut order: Vec<usize> = (0..input.pieces.len()).collect();
    order.sort_by(|&a, &b| areas[b].total_cmp(&areas[a]));
    let mut sorted = areas.clone();
    sorted.sort_by(f64::total_cmp);
    let cut = sorted[(sorted.len() * 3) / 5];
    let large: Vec<bool> = areas.iter().map(|&a| a >= cut).collect();
    let empty = { let mut p = SPProblem::new(inst.clone()).unwrap(); p.change_strip_width(l).unwrap(); p };
    let sep_cfg = SeparatorConfig { iter_no_imprv_limit: iters, strike_limit: strikes, n_workers: 1,
        log_level: DEFAULT_SPARROW_CONFIG.expl_cfg.separator_config.log_level, sample_config: sample };
    let mut sep = Separator::new(empty.clone(), Xoshiro256PlusPlus::seed_from_u64(rng.random()), sep_cfg);

    while Instant::now() < shared.end {
        let inc = shared.best.lock().unwrap().clone();
        let target = inc.n + 1;
        if target > shared.upper { break; }
        // Load the incumbent, extend the strip, and add one set.
        let queue: Vec<usize> = order.iter().flat_map(|&i| std::iter::repeat(i).take(input.pieces[i].quantity)).collect();
        let mut prob = empty.clone();
        for &(idx, dt) in &inc.items { prob.place_item(SPPlacement { item_idx: idx, d_transf: dt }); }
        let ext_w = l * (1.0 + cfg.ext / target as f32);
        prob.change_strip_width(ext_w).unwrap();
        for &i in &queue {
            let found = {
                let layout = prob.layout();
                let item = inst.item(i);
                match search_placement(layout, item, None, LBFEvaluator::new(layout, item), sample, &mut rng) {
                    (Some((dt, SampleEval::Clear { .. })), _) => Some(dt),
                    _ => {
                        let b = layout.container().outer_cd().bbox();
                        UniformBBoxSampler::new(b, item, b).map(|s| s.sample(&mut rng))
                    }
                }
            };
            match found {
                Some(dt) => { prob.place_item(SPPlacement { item_idx: i, d_transf: dt }); }
                None => return, // a piece cannot be oriented to fit this fabric in this rotation mode
            }
        }
        sep.prob = prob;
        sep.change_strip_width(ext_w, Some(f32::MAX)).unwrap(); // rebuild tracker and workers

        let stagnation = shared.since.lock().unwrap().elapsed().as_secs_f64();
        let slice = (1.0 + stagnation * (0.5 + rng.random_range(0.0..1.0))).min(60.0);
        let mut term = Term { shared: &shared, slice_end: shared.end, target };
        term.new_timeout(Duration::from_secs_f64(slice));

        let mut pool: Vec<(SPSolution, f32)> = vec![];
        loop {
            let (sol, ct) = sep.separate(&term, &mut Silent);
            let loss = ct.get_total_loss();
            sep.rollback(&sol, Some(&ct));
            if loss == 0.0 && sep.prob.layout().is_collision_free() {
                let w = sep.prob.strip_width();
                if w <= l * 1.000001 {
                    publish(&shared, &input, &inst, &sep, target, cfg);
                    break;
                }
                let next = (w * (1.0 - cfg.shrink)).max(l);
                let at = rng.random_range(0.0..w);
                if sep.change_strip_width(next, Some(at)).is_err() { break; }
                pool.clear();
            } else {
                if term.kill() { break; }
                let at = pool.partition_point(|(_, o)| *o < loss);
                pool.insert(at, (sol, loss));
                pool.truncate(8);
                let r: f32 = rng.random_range(0.0f32..1.0);
                let pick = ((r * r) * pool.len() as f32) as usize;
                let chosen = pool[pick.min(pool.len() - 1)].0.clone();
                sep.prob.restore(&chosen);
                let w = sep.prob.strip_width();
                sep.change_strip_width(w, Some(f32::MAX)).unwrap();
                disrupt(&mut sep, &large, &mut rng);
            }
            if term.kill() { break; }
        }
    }
}

fn main() -> Result<()> {
    let args: Vec<_> = std::env::args().collect();
    let input: Input = serde_json::from_slice(&std::fs::read(args.get(1).context("input path required")?)?)?;
    let budget: f64 = args.get(2).map_or(Ok(110.), |s| s.parse())?;
    let seed: u64 = args.get(3).map_or(Ok(42), |s| s.parse())?;
    let opt = |k: &str| args.iter().find_map(|a| a.strip_prefix(&format!("--{k}=")).map(str::to_string));
    let cores = std::thread::available_parallelism().map_or(4, |n| n.get());
    let workers: usize = opt("workers").map_or(Ok(cores.min(8)), |s| s.parse())?;
    let rot = opt("rot").unwrap_or_else(|| "mix".into());
    let ext = opt("ext").map(|s| s.parse::<f32>()).transpose()?;
    let shrink: f32 = opt("shrink").map_or(Ok(0.004), |s| s.parse())?;
    let sep_dist: f32 = opt("sep").map_or(Ok(1.02), |s| s.parse())?;
    let tol: f32 = opt("tol").map_or(Ok(0.001), |s| s.parse())?;
    let iters: usize = opt("iters").map_or(Ok(40), |s| s.parse())?;
    let strikes: usize = opt("strikes").map_or(Ok(2), |s| s.parse())?;
    let sample = SampleConfig { n_container_samples: opt("samples").map_or(Ok(50), |s| s.parse())?, n_focussed_samples: 25, n_coord_descents: 3 };

    let blocks: usize = opt("blocks").map_or(Ok(workers / 2), |s| s.parse())?.min(workers);
    let patience: f32 = opt("patience").map_or(Ok(1.5), |s| s.parse())?;
    let fill: f64 = opt("fill").map_or(Ok(0.68), |s| s.parse())?;
    let start = Instant::now();
    let end = start + Duration::from_secs_f64((budget - 0.05).max(0.05));
    let set_area: f64 = input.pieces.iter().map(|p| area(p) * p.quantity as f64).sum();
    let upper = (input.L * input.W / set_area).floor() as usize;
    let input = Arc::new(input);
    let shared = Arc::new(Shared {
        best: Mutex::new(Incumbent { n: 0, width: 0.0, items: vec![] }),
        n: AtomicUsize::new(0), since: Mutex::new(start), start, end, upper,
    });
    let tol = (tol > 0.0).then_some(tol);
    for i in 0..workers.max(1) {
        const ROTS: [Rot; 8] = [Rot::D2, Rot::D4, Rot::Cont, Rot::D2, Rot::D4, Rot::D2, Rot::Cont, Rot::D4];
        const EXTS: [f32; 8] = [0.0, 1.0, 0.0, 0.7, 0.0, 1.2, 0.7, 0.4];
        let r = match rot.as_str() { "cont" => Rot::Cont, "d2" => Rot::D2, "d4" => Rot::D4, _ => ROTS[i % 8] };
        let cfg = Cfg { rot: r, ext: ext.unwrap_or(EXTS[i % 8]), shrink };
        let inst = build_instance(&input, upper, r, sep_dist, tol)?;
        let (shared, input) = (shared.clone(), input.clone());
        let seed = seed.wrapping_add(i as u64 * 1_000_003);
        // The last `blocks` workers optimise repeatable blocks of 1, 2, 4, 3, ... sets instead.
        if i + blocks >= workers.max(1) {
            let first = (workers.max(1) - 1 - i) * CYCLE_STEP;
            std::thread::spawn(move || block_worker(shared, input, inst, first, seed, sample, patience, fill));
        } else {
            std::thread::spawn(move || worker(shared, input, inst, cfg, seed, sample, iters, strikes));
        }
    }
    while Instant::now() < end && shared.n.load(Ordering::Relaxed) < upper {
        std::thread::sleep(Duration::from_millis(20));
    }
    let n = shared.n.load(Ordering::Relaxed);
    let _guard = shared.best.lock().unwrap();
    emit(json!({"type":"progress","phase":"complete","elapsed":start.elapsed().as_secs_f64(),"upper_bound":upper,"search_sets":n}));
    std::process::exit(0);
}
