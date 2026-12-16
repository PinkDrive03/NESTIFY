//! Soft candidates: native uniform/focused sampling and continuous descent are retained.
use crate::controller::Flags;
use jagua_rs::{
    entities::{Item, Layout, PItemKey},
    geometry::{DTransformation, geo_traits::Transformable},
};
use serde_json::{Value, json};
use sparrow::augmentation::CandidateProvider;
use std::sync::{
    Mutex,
    atomic::{AtomicU64, Ordering},
};

#[derive(Clone)]
struct Motif {
    a: usize,
    b: usize,
    offset: (f32, f32),
    angle: f32,
    density: f32,
    demand: Vec<usize>,
    epoch: u64,
}
struct State {
    motifs: Vec<Motif>,
    epoch: u64,
    counts: Vec<usize>,
    target: Vec<usize>,
    bottleneck: Vec<u64>,
    failures: usize,
    cooldown: u64,
}
pub struct Portfolio {
    flags: Flags,
    state: Mutex<State>,
    sequence: AtomicU64,
    proposed: AtomicU64,
    accepted: AtomicU64,
    disabled: AtomicU64,
    seed: u64,
}
fn halton(mut n: u64, base: u64) -> f32 {
    let (mut f, mut x) = (1., 0.);
    while n > 0 {
        f /= base as f32;
        x += f * (n % base) as f32;
        n /= base
    }
    x
}
impl Portfolio {
    pub fn new(flags: Flags, seed: u64, n: usize) -> Self {
        Self {
            flags,
            state: Mutex::new(State {
                motifs: vec![],
                epoch: 0,
                counts: vec![0; n],
                target: vec![0; n],
                bottleneck: vec![0; n],
                failures: 0,
                cooldown: 0,
            }),
            sequence: AtomicU64::new(1),
            proposed: AtomicU64::new(0),
            accepted: AtomicU64::new(0),
            disabled: AtomicU64::new(0),
            seed,
        }
    }
    pub fn update(&self, l: &Layout, target: Vec<usize>, failed: Option<usize>) {
        let mut s = self.state.lock().unwrap_or_else(|e| e.into_inner());
        s.epoch += 1;
        s.target = target;
        s.counts.fill(0);
        if let Some(i) = failed {
            s.bottleneck[i] += 1;
            s.failures += 1;
            if self.flags.decompose && s.failures >= 2 {
                s.motifs.clear();
                s.cooldown = s.epoch + 2;
                s.failures = 0;
            }
        }
        for pi in l.placed_items().values() {
            s.counts[pi.item().idx()] += 1;
        }
        if !self.flags.motif || failed.is_some() || s.epoch <= s.cooldown {
            return;
        }
        // Motifs are learned from the CURRENT layout, never loaded by dataset identity.
        let epoch = s.epoch;
        let n = s.counts.len();
        let placed: Vec<_> = l.placed_items().values().collect();
        if self.flags.decompose {
            s.motifs.retain(|m| epoch.saturating_sub(m.epoch) <= 3);
        }
        for a in placed.iter().take(128) {
            let at = a.d_transf();
            let (x, y) = at.translation();
            let (sa, ca) = at.rotation().sin_cos();
            let mut neighbors: Vec<_> = placed
                .iter()
                .filter(|b| !std::ptr::eq(**b, *a))
                .map(|b| {
                    let (bx, by) = b.d_transf().translation();
                    ((bx - x).hypot(by - y), *b)
                })
                .collect();
            neighbors.sort_by(|a, b| a.0.total_cmp(&b.0));
            for (_, b) in neighbors.into_iter().take(2) {
                let bt = b.d_transf();
                let (bx, by) = bt.translation();
                let ab = a.shape().bbox();
                let bb = b.shape().bbox();
                let union = (ab.x_max.max(bb.x_max) - ab.x_min.min(bb.x_min))
                    * (ab.y_max.max(bb.y_max) - ab.y_min.min(bb.y_min));
                let density =
                    (a.item().shape_orig().area() + b.item().shape_orig().area()) / union.max(1e-9);
                if density < 0.45 {
                    continue;
                }
                let (ai, bi) = (a.item().idx(), b.item().idx());
                let mut demand = vec![0; n];
                demand[ai] += 1;
                demand[bi] += 1;
                let m = Motif {
                    a: ai,
                    b: bi,
                    offset: (
                        ca * (bx - x) + sa * (by - y),
                        -sa * (bx - x) + ca * (by - y),
                    ),
                    angle: bt.rotation() - at.rotation(),
                    density,
                    demand,
                    epoch,
                };
                if !s.motifs.iter().any(|o| {
                    o.a == ai
                        && o.b == bi
                        && (o.offset.0 - m.offset.0).abs() < 1.
                        && (o.offset.1 - m.offset.1).abs() < 1.
                }) {
                    s.motifs.push(m);
                }
            }
        }
        s.motifs.sort_by(|a, b| b.density.total_cmp(&a.density));
        s.motifs.truncate(128);
    }
    pub fn telemetry(&self) -> Value {
        let s = self.state.lock().unwrap_or_else(|e| e.into_inner());
        json!({"motifs":s.motifs.len(),"proposed":self.proposed.load(Ordering::Relaxed),"accepted_into_native_sample_pool":self.accepted.load(Ordering::Relaxed),"automatic_disable":self.disabled.load(Ordering::Relaxed)>0})
    }
}
impl CandidateProvider for Portfolio {
    fn proposals(
        &self,
        l: &Layout,
        item: &Item,
        reference: Option<PItemKey>,
    ) -> Vec<DTransformation> {
        if self.disabled.load(Ordering::Relaxed) > 0 {
            return vec![];
        }
        // International strip inputs may have discrete angle restrictions. Do
        // not silently expand their allowed search space through this hook.
        if item.allowed_orientations().rotations()
            != &jagua_rs::geometry::geo_enums::RotationRange::Continuous
        {
            return vec![];
        }
        let mut out = Vec::with_capacity(24);
        let bb = l.container().outer_cd().bbox();
        let angle = reference
            .map(|k| l.placed_items()[k].d_transf().rotation())
            .unwrap_or(0.);
        if self.flags.boundary {
            // Exact transformed CD bbox, rather than a rotated bounding rectangle.
            let shape = item
                .shape_cd()
                .transform_clone(&DTransformation::new(angle, (0., 0.)).compose());
            let ib = shape.bbox();
            let y = reference
                .map(|k| l.placed_items()[k].d_transf().translation().1)
                .unwrap_or(bb.y_min - ib.y_min);
            let x = reference
                .map(|k| l.placed_items()[k].d_transf().translation().0)
                .unwrap_or(bb.x_min - ib.x_min);
            out.extend([
                DTransformation::new(angle, (bb.x_min - ib.x_min, y)),
                DTransformation::new(angle, (bb.x_max - ib.x_max, y)),
                DTransformation::new(angle, (x, bb.y_min - ib.y_min)),
                DTransformation::new(angle, (x, bb.y_max - ib.y_max)),
            ]);
            for (k, p) in l.placed_items().iter().take(2) {
                if Some(k) == reference {
                    continue;
                }
                let b = p.shape().bbox();
                out.push(DTransformation::new(
                    angle,
                    (b.x_max - ib.x_min, b.y_min - ib.y_min),
                ));
                out.push(DTransformation::new(
                    angle,
                    (b.x_min - ib.x_min, b.y_max - ib.y_min),
                ));
            }
        }
        if self.flags.qmc {
            let mut sites: Vec<(f32, f32)> = vec![];
            let radius = item.shape_cd().area().sqrt() * 0.15;
            for _ in 0..12 {
                let k = self.sequence.fetch_add(1, Ordering::Relaxed) + self.seed % 997;
                let x = bb.x_min + halton(k, 2) * bb.width();
                let y = bb.y_min + halton(k, 3) * bb.height();
                if sites.iter().any(|&(a, b)| (a - x).hypot(b - y) < radius) {
                    continue;
                }
                sites.push((x, y));
                out.push(DTransformation::new(
                    halton(k, 5) * std::f32::consts::TAU,
                    (x, y),
                ));
                if sites.len() >= 6 {
                    break;
                }
            }
        }
        if self.flags.motif {
            let s = self.state.lock().unwrap_or_else(|e| e.into_inner());
            let idx = item.idx();
            let mut motifs: Vec<_> = s.motifs.iter().filter(|m| m.b == idx).collect();
            if self.flags.demand {
                motifs.sort_by(|a, b| {
                    let score = |m: &&Motif| {
                        let balance: f32 = m
                            .demand
                            .iter()
                            .enumerate()
                            .map(|(i, &q)| {
                                q as f32 * ((s.target[i].saturating_sub(s.counts[i])) as f32 + 1.)
                                    / (s.target[i].max(1) as f32)
                            })
                            .sum();
                        m.density * (1. + balance + 0.1 * s.bottleneck[idx] as f32)
                    };
                    score(&b).total_cmp(&score(&a))
                });
            }
            for m in motifs.into_iter().take(4) {
                for (k, p) in l
                    .placed_items()
                    .iter()
                    .filter(|(_, p)| p.item().idx() == m.a)
                    .take(2)
                {
                    if Some(k) == reference {
                        continue;
                    }
                    let dt = p.d_transf();
                    let (sa, ca) = dt.rotation().sin_cos();
                    let (x, y) = dt.translation();
                    out.push(DTransformation::new(
                        dt.rotation() + m.angle,
                        (
                            x + ca * m.offset.0 - sa * m.offset.1,
                            y + sa * m.offset.0 + ca * m.offset.1,
                        ),
                    ));
                }
            }
        }
        out.truncate(24);
        out
    }
    fn feedback(&self, n: usize, accepted: usize) {
        let total = self.proposed.fetch_add(n as u64, Ordering::Relaxed) + n as u64;
        self.accepted.fetch_add(accepted as u64, Ordering::Relaxed);
        // Conservative kill switch for a completely unproductive candidate portfolio.
        if self.flags.select && total >= 4096 && self.accepted.load(Ordering::Relaxed) == 0 {
            self.disabled.store(1, Ordering::Relaxed);
        }
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn halton_is_bounded_and_nonconstant() {
        let v: Vec<_> = (1..100).map(|n| halton(n, 2)).collect();
        assert!(v.iter().all(|x| *x > 0. && *x < 1.));
        assert_ne!(v[0], v[1]);
    }
    #[test]
    fn motifs_are_soft_and_demand_vectors_are_consistent() {
        let input: crate::model::Input =
            serde_json::from_value(serde_json::json!({"L":100,"W":100,"pieces":[
            {"id":"a","quantity":1,"vertices":[[0,0],[10,0],[10,10],[0,10]]},
            {"id":"b","quantity":1,"vertices":[[0,0],[8,0],[8,12],[0,12]]}]}))
            .unwrap();
        let cfg = sparrow::config::DEFAULT_SPARROW_CONFIG;
        let importer = jagua_rs::io::import::Importer::new(cfg.cde_config, None, None);
        let proto = crate::model::import(&input, &importer).unwrap();
        let poses = vec![
            crate::model::Pose {
                item: 0,
                angle: 0.,
                x: 0.,
                y: 0.,
            },
            crate::model::Pose {
                item: 1,
                angle: 0.,
                x: 11.02,
                y: 0.,
            },
        ];
        let prob = crate::model::from_poses(
            crate::model::instance(&proto, 2, 102.04),
            &poses,
            102.04,
            1.02,
        )
        .unwrap();
        let f = Flags::parse("motif,demand,decompose");
        let provider = Portfolio::new(f, 42, 2);
        provider.update(prob.layout(), vec![2, 2], None);
        {
            let state = provider.state.lock().unwrap();
            assert!(!state.motifs.is_empty());
            for m in &state.motifs {
                assert_eq!(m.demand.iter().sum::<usize>(), 2);
                assert_eq!(m.demand.len(), 2);
            }
        }
        provider.update(prob.layout(), vec![2, 2], Some(0));
        provider.update(prob.layout(), vec![2, 2], Some(0));
        assert!(provider.state.lock().unwrap().motifs.is_empty());
        // Decomposition removes suggestions, never items or native degrees of freedom.
        assert_eq!(prob.layout().placed_items().len(), 2);
    }
}
