//! Minimal IU adapter. Sparrow source is the independent pristine checkout.
mod controller;
mod model;
use anyhow::Result;
use controller::Deadline;
use jagua_rs::{Instant, io::import::Importer, probs::spp::entities::SPSolution};
use model::*;
use rand::{RngExt, SeedableRng, rngs::Xoshiro256PlusPlus};
use serde_json::json;
use sparrow::{
    config::DEFAULT_SPARROW_CONFIG,
    optimizer::{self, lbf::LBFBuilder},
    util::{
        listener::{ReportType, SolutionListener},
        terminator::Terminator,
    },
};
use std::time::Duration;
struct Listener<'a> {
    input: &'a Input,
    start: Instant,
    width: f64,
}
impl SolutionListener for Listener<'_> {
    fn report(&mut self, r: ReportType, s: &SPSolution) {
        if matches!(
            r,
            ReportType::ExplFeas | ReportType::CmprFeas | ReportType::Final
        ) && s.strip_width() as f64 <= self.width
        {
            publish(
                self.input,
                &poses(s, SEARCH_GAP),
                self.start.elapsed().as_secs_f64(),
                false,
            );
        }
    }
}
fn main() -> Result<()> {
    let a: Vec<_> = std::env::args().collect();
    let input = read(&a[1])?;
    let seconds: f64 = a.get(2).map(|s| s.parse()).transpose()?.unwrap_or(10.);
    let seed: u64 = a.get(3).map(|s| s.parse()).transpose()?.unwrap_or(42);
    let start = Instant::now();
    let mut term = Deadline::until(start + Duration::from_secs_f64(seconds.clamp(0.01, 119.)));
    let mut rng = Xoshiro256PlusPlus::seed_from_u64(seed);
    let c = DEFAULT_SPARROW_CONFIG;
    let importer = Importer::new(
        c.cde_config,
        c.poly_simpl_tolerance,
        c.narrow_concavity_cutoff_ratio,
    );
    let proto = import(&input, &importer)?;
    let width = input.L + 2. * SEARCH_GAP;
    let mut listener = Listener {
        input: &input,
        start,
        width,
    };
    let mut target = 1;
    while target <= upper(&input) && !term.kill() {
        let inst = instance(&proto, target, width);
        let b = LBFBuilder::new(
            inst.clone(),
            Xoshiro256PlusPlus::seed_from_u64(rng.random()),
            sparrow::consts::LBF_SAMPLE_CONFIG,
        )?
        .construct()?;
        let mut s = b.prob.save();
        if s.strip_width() as f64 > width && !term.kill() {
            let remain = term
                .global
                .saturating_duration_since(Instant::now())
                .as_secs_f64();
            let time = remain.min(3.).max(0.001);
            let mut ex = c.expl_cfg;
            ex.separator_config.n_workers = 1;
            ex.time_limit = Duration::from_secs_f64(time * 0.8);
            let mut co = c.cmpr_cfg;
            co.separator_config.n_workers = 1;
            co.time_limit = Duration::from_secs_f64(time * 0.2);
            s = optimizer::optimize(
                inst,
                Xoshiro256PlusPlus::seed_from_u64(rng.random()),
                &mut listener,
                &mut term,
                &ex,
                &co,
                Some(&s),
            )?;
            term.local = term.global;
        }
        if s.strip_width() as f64 <= width {
            publish(
                &input,
                &poses(&s, SEARCH_GAP),
                start.elapsed().as_secs_f64(),
                false,
            );
            target += 1;
        }
    }
    emit(json!({"type":"done","elapsed":start.elapsed().as_secs_f64()}));
    Ok(())
}
