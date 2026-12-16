//! Geometry reconstruction vs native snapshot restore microbenchmark.
#[path = "../model.rs"]
mod model;
use anyhow::Result;
use jagua_rs::{io::import::Importer, probs::spp::entities::SPProblem};
use sparrow::config::DEFAULT_SPARROW_CONFIG;
use std::{
    hint::black_box,
    time::{Duration, Instant},
};
fn main() -> Result<()> {
    let a: Vec<_> = std::env::args().collect();
    let input = model::read(&a[1])?;
    let c = DEFAULT_SPARROW_CONFIG;
    let importer = Importer::new(
        c.cde_config,
        c.poly_simpl_tolerance,
        c.narrow_concavity_cutoff_ratio,
    );
    let proto = model::import(&input, &importer)?;
    let width = input.L + 2. * model::SEARCH_GAP;
    let poses = model::shelves(
        &input,
        model::upper(&input),
        Instant::now() + Duration::from_secs(1),
    );
    let n = poses.len() / model::per_set(&input);
    let original = model::from_poses(
        model::instance(&proto, n + 1, width),
        &poses,
        width,
        model::SEARCH_GAP,
    )?;
    let snapshot = original.save();
    let repeats = 50;
    let start = Instant::now();
    for _ in 0..repeats {
        black_box(model::from_poses(
            model::instance(&proto, n + 1, width),
            &poses,
            width,
            model::SEARCH_GAP,
        )?);
    }
    let reconstruction = start.elapsed().as_secs_f64();
    let start = Instant::now();
    for _ in 0..repeats {
        let mut p = SPProblem::new(model::instance(&proto, n + 1, width))?;
        p.restore(&snapshot);
        p.change_strip_width(width as f32)?;
        black_box(p);
    }
    let restore = start.elapsed().as_secs_f64();
    println!(
        "{}",
        serde_json::json!({"pieces":poses.len(),"repeats":repeats,"reconstruction_seconds":reconstruction,"native_snapshot_seconds":restore,"microbenchmark_only":true})
    );
    Ok(())
}
