use anyhow::{Context, Result};
use jagua_rs::{
    geometry::DTransformation,
    io::import::ext_to_int_transformation,
    probs::spp::{
        entities::{SPInstance, SPPlacement, SPProblem, SPSolution},
        io::{ext_repr::ExtSPInstance, import_instance},
    },
};
use serde::{Deserialize, Serialize};
use serde_json::{Value, json};
use std::io::{self, BufRead, Write};

pub const SEARCH_GAP: f64 = 1.02;
#[derive(Clone, Deserialize)]
pub struct Piece {
    pub id: String,
    pub quantity: usize,
    pub vertices: Option<Vec<[f64; 2]>>,
    pub radius: Option<f64>,
}
#[derive(Clone, Deserialize)]
#[allow(non_snake_case)]
pub struct Input {
    pub L: f64,
    pub W: f64,
    pub pieces: Vec<Piece>,
}
#[derive(Clone, Copy, Debug, Serialize)]
pub struct Pose {
    pub item: usize,
    pub angle: f64,
    pub x: f64,
    pub y: f64,
}

pub fn emit(v: Value) {
    println!("{}", v);
    let _ = io::stdout().flush();
}
pub fn area(p: &Piece) -> f64 {
    if let Some(r) = p.radius {
        return std::f64::consts::PI * r * r;
    }
    let v = p.vertices.as_ref().unwrap();
    let o = v[0];
    (0..v.len())
        .map(|i| {
            let a = v[i];
            let b = v[(i + 1) % v.len()];
            (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
        })
        .sum::<f64>()
        .abs()
        / 2.
}
pub fn bbox(p: &Piece, angle: f64) -> [f64; 4] {
    if let Some(r) = p.radius {
        return [-r, -r, r, r];
    }
    let (s, c) = angle.sin_cos();
    p.vertices.as_ref().unwrap().iter().fold(
        [
            f64::INFINITY,
            f64::INFINITY,
            f64::NEG_INFINITY,
            f64::NEG_INFINITY,
        ],
        |b, v| {
            let x = c * v[0] - s * v[1];
            let y = s * v[0] + c * v[1];
            [b[0].min(x), b[1].min(y), b[2].max(x), b[3].max(y)]
        },
    )
}
pub fn per_set(input: &Input) -> usize {
    input.pieces.iter().map(|p| p.quantity).sum()
}
pub fn upper(input: &Input) -> usize {
    (input.L * input.W
        / input
            .pieces
            .iter()
            .map(|p| area(p) * p.quantity as f64)
            .sum::<f64>())
    .floor() as usize
}
pub fn solution(input: &Input, poses: &[Pose]) -> Value {
    let mut counts = vec![0; input.pieces.len()];
    let placements: Vec<_> = poses
        .iter()
        .map(|original| {
            // f32 import/rotation rounding can place an otherwise boundary-contacting
            // vertex a few microns outside. Correct with a rigid f64 translation;
            // the independent gate still checks ALL resulting pair clearances.
            let mut t = *original;
            let b = bbox(&input.pieces[t.item], t.angle);
            if b[2] - b[0] <= input.L {
                t.x = t.x.max(-b[0]).min(input.L - b[2]);
            }
            if b[3] - b[1] <= input.W {
                t.y = t.y.max(-b[1]).min(input.W - b[3]);
            }
            let p = &input.pieces[t.item];
            let sid = counts[t.item] / p.quantity + 1;
            counts[t.item] += 1;
            if p.radius.is_some() {
                json!({"set_id":sid,"piece_id":p.id,"center":[t.x,t.y]})
            } else {
                let (s, c) = t.angle.sin_cos();
                let v: Vec<_> = p
                    .vertices
                    .as_ref()
                    .unwrap()
                    .iter()
                    .map(|v| [t.x + c * v[0] - s * v[1], t.y + s * v[0] + c * v[1]])
                    .collect();
                json!({"set_id":sid,"piece_id":p.id,"vertices":v})
            }
        })
        .collect();
    json!({"placements":placements})
}
pub fn poses(sol: &SPSolution, pad: f64) -> Vec<Pose> {
    sol.layout_snapshot()
        .placed_items()
        .values()
        .map(|pi| {
            let dt = pi.d_transf();
            let a = dt.rotation() as f64;
            let (s, c) = a.sin_cos();
            let pre = pi.item().shape_orig().pre_transform.translation();
            let tr = dt.translation();
            Pose {
                item: pi.item().idx(),
                angle: a,
                x: tr.0 as f64 + c * pre.0 as f64 - s * pre.1 as f64 - pad,
                y: tr.1 as f64 + s * pre.0 as f64 + c * pre.1 as f64 - pad,
            }
        })
        .collect()
}
pub fn publish(input: &Input, poses: &[Pose], elapsed: f64, ack: bool) -> bool {
    emit(
        json!({"type":"candidate","phase":"validation","elapsed":elapsed,"solution":solution(input,poses),"requires_ack":ack}),
    );
    if !ack {
        return true;
    }
    let mut line = String::new();
    if io::stdin().lock().read_line(&mut line).is_err() {
        return false;
    }
    serde_json::from_str::<Value>(&line)
        .ok()
        .and_then(|v| v.get("accepted").and_then(Value::as_bool))
        .unwrap_or(false)
}
pub fn import(input: &Input, importer: &jagua_rs::io::import::Importer) -> Result<SPInstance> {
    let items:Vec<_>=input.pieces.iter().enumerate().map(|(i,p)|{
        let points=if let Some(r)=p.radius{let r=r/(std::f64::consts::PI/96.).cos()+0.002;
            (0..96).map(|j|{let a=(2*j+1) as f64*std::f64::consts::PI/96.;[r*a.cos(),r*a.sin()]}).collect()
        }else{p.vertices.clone().unwrap()};
        json!({"id":i,"demand":p.quantity,"orientation":{"rotation":{"mode":"continuous"}},"shape":{"type":"simple_polygon","data":points}})
    }).collect();
    // jagua offsets BOTH items and container by g/2. Grow each dimension by 2g
    // and export with translation -g, so item-item clearance and edge contact
    // are independent. No extra hard boundary clearance is imposed on the input.
    let ext: ExtSPInstance = serde_json::from_value(
        json!({"name":"IU-demand","strip_height":input.W+2.*SEARCH_GAP,"min_item_separation":SEARCH_GAP,"items":items}),
    )?;
    import_instance(importer, &ext)
}
pub fn instance(proto: &SPInstance, target: usize, width: f64) -> SPInstance {
    let items = proto
        .items
        .iter()
        .map(|(i, q)| (i.clone(), q * target))
        .collect();
    let mut strip = proto.base_strip;
    strip.set_width(width as f32);
    SPInstance::new(items, strip)
}
pub fn from_poses(inst: SPInstance, poses: &[Pose], width: f64, pad: f64) -> Result<SPProblem> {
    let mut p = SPProblem::new(inst)?;
    p.change_strip_width(width as f32)?;
    for t in poses {
        let dt = ext_to_int_transformation(
            &DTransformation::new(t.angle as f32, ((t.x + pad) as f32, (t.y + pad) as f32)),
            &p.instance().item(t.item).shape_orig().pre_transform,
        );
        p.place_item(SPPlacement {
            item_idx: t.item,
            d_transf: dt,
        });
    }
    Ok(p)
}
pub fn read(path: &str) -> Result<Input> {
    serde_json::from_slice(&std::fs::read(path)?).context("IU input JSON")
}

pub fn shelves(input: &Input, limit: usize, deadline: std::time::Instant) -> Vec<Pose> {
    let mut order: Vec<_> = input
        .pieces
        .iter()
        .enumerate()
        .flat_map(|(i, p)| std::iter::repeat_n(i, p.quantity))
        .collect();
    order.sort_by(|&a, &b| {
        let a = bbox(&input.pieces[a], 0.);
        let b = bbox(&input.pieces[b], 0.);
        (b[3] - b[1]).total_cmp(&(a[3] - a[1]))
    });
    let mut rows: Vec<(f64, f64, f64)> = vec![];
    let mut committed = vec![];
    for _ in 0..limit {
        if std::time::Instant::now() >= deadline {
            break;
        }
        let old_rows = rows.clone();
        let old_len = committed.len();
        let mut ok = true;
        for &i in &order {
            let b = bbox(&input.pieces[i], 0.);
            let w = b[2] - b[0];
            let h = b[3] - b[1];
            let j = if let Some(j) = rows.iter().position(|r| h <= r.1 && r.2 + w <= input.L) {
                j
            } else {
                let y = rows.last().map_or(0., |r| r.0 + r.1 + SEARCH_GAP);
                if w > input.L || y + h > input.W {
                    ok = false;
                    break;
                }
                rows.push((y, h, 0.));
                rows.len() - 1
            };
            let r = &mut rows[j];
            committed.push(Pose {
                item: i,
                angle: 0.,
                x: r.2 - b[0],
                y: r.0 - b[1],
            });
            r.2 += w + SEARCH_GAP;
        }
        if !ok {
            committed.truncate(old_len);
            rows = old_rows;
            let _ = rows;
            break;
        }
    }
    committed
}
