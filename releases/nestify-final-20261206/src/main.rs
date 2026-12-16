//! Final candidate DA-SA Sparrow; frozen B2 remains an independent control. Upstream geometry/search remains in separately licensed vendor crates.
use anyhow::{Context, Result};
use jagua_rs::{Instant, geometry::DTransformation};
use jagua_rs::io::import::{Importer, ext_to_int_transformation};
use jagua_rs::probs::spp::{entities::{SPProblem, SPPlacement, SPSolution}, io::{ext_repr::ExtSPInstance, import_instance}};
use rand::{SeedableRng, RngExt, rngs::Xoshiro256PlusPlus};
use serde::Deserialize;
use serde_json::{Value, json};
use sparrow::{config::DEFAULT_SPARROW_CONFIG, eval::{lbf_evaluator::LBFEvaluator, sample_eval::SampleEval},
    sample::{search::{search_placement, SampleConfig}, uniform_sampler::UniformBBoxSampler},
    optimizer::separator::Separator, util::{terminator::{BasicTerminator, Terminator},
    listener::{SolutionListener, ReportType, SeparationProgress, OptimizationPhase}}};
use std::{io::{self, Write}, time::Duration};

#[derive(Clone, Deserialize)]
struct Piece { id: String, quantity: usize, vertices: Option<Vec<[f64;2]>>, radius: Option<f64> }
#[derive(Deserialize)]
#[allow(non_snake_case)]
struct Input { L: f64, W: f64, pieces: Vec<Piece> }
#[derive(Clone, Copy)]
struct Pose { item:usize, angle:f64, x:f64, y:f64 }
fn emit(v:Value) { println!("{}",v); let _=io::stdout().flush(); }
fn area(p:&Piece)->f64 {
    if let Some(r)=p.radius {return std::f64::consts::PI*r*r;}
    let v=p.vertices.as_ref().unwrap();
    (0..v.len()).map(|i|v[i][0]*v[(i+1)%v.len()][1]-v[i][1]*v[(i+1)%v.len()][0]).sum::<f64>().abs()/2.0
}
fn placement(p:&Piece,t:Pose,set:usize)->Value {
    if p.radius.is_some() {json!({"set_id":set,"piece_id":p.id,"center":[t.x,t.y]})}
    else {let (s,c)=t.angle.sin_cos();
        let v:Vec<_>=p.vertices.as_ref().unwrap().iter().map(|[x,y]|[t.x+c*x-s*y,t.y+s*x+c*y]).collect();
        json!({"set_id":set,"piece_id":p.id,"vertices":v})}
}
fn poses_json(input:&Input,poses:&[Pose])->Value {
    let mut counts=vec![0;input.pieces.len()];
    let out:Vec<_>=poses.iter().map(|&t|{let p=&input.pieces[t.item];let sid=counts[t.item]/p.quantity+1;counts[t.item]+=1;placement(p,t,sid)}).collect();
    json!({"placements":out})
}
fn solution_poses(sol:&SPSolution)->Vec<Pose> {
    sol.layout_snapshot().placed_items().values().map(|pi|{
        // Reconstruct in f64 from the original vertices. Avoid f32 SVG/degree round trips.
        let dt=pi.d_transf();let a=dt.rotation() as f64;let (s,c)=a.sin_cos();
        let pre=pi.item().shape_orig().pre_transform.translation();let tr=dt.translation();
        Pose {item:pi.item().idx(),angle:a,x:tr.0 as f64+c*pre.0 as f64-s*pre.1 as f64,
            y:tr.1 as f64+s*pre.0 as f64+c*pre.1 as f64}
    }).collect()
}
fn report(input:&Input,sol:&SPSolution,n:usize,start:Instant) {
    emit(json!({"type":"candidate","phase":"validation","target_sets":n,"elapsed":start.elapsed().as_secs_f64(),"solution":poses_json(input,&solution_poses(sol))}));
}

// M0: first-fit shelf packing of rigid axis-aligned bounding boxes.
// Each set is committed atomically. Failed partial sets are discarded.
fn shelves(input:&Input,upper:usize,deadline:Instant)->Vec<Pose> {
    let mut order:Vec<usize>=input.pieces.iter().enumerate().flat_map(|(i,p)|std::iter::repeat_n(i,p.quantity)).collect();
    let bbox=|i:usize|{let p=&input.pieces[i];
        if let Some(r)=p.radius {[-r,-r,r,r]} else {p.vertices.as_ref().unwrap().iter().fold([f64::INFINITY,f64::INFINITY,f64::NEG_INFINITY,f64::NEG_INFINITY],|b,v|[b[0].min(v[0]),b[1].min(v[1]),b[2].max(v[0]),b[3].max(v[1])])}};
    order.sort_by(|a,b|{let a=bbox(*a);let b=bbox(*b);(b[3]-b[1]).total_cmp(&(a[3]-a[1]))});
    let mut rows:Vec<(f64,f64,f64)>=vec![]; // y, height, next x
    let mut best=vec![];
    for _ in 0..upper {
        if Instant::now()>=deadline {break;}
        let mut trial=best.clone();let mut rs=rows.clone();let mut ok=true;
        for &i in &order {
            let b=bbox(i);let w=b[2]-b[0];let h=b[3]-b[1];
            let row=rs.iter().position(|r|h<=r.1 && r.2+w<=input.L-0.6);
            let row=match row {Some(r)=>r,None=>{
                let y=rs.last().map_or(0.6,|r|r.0+r.1+1.06);
                if y+h>input.W-0.6 || w>input.L-1.2 {ok=false;break;}
                rs.push((y,h,0.6));rs.len()-1}};
            let r=&mut rs[row];trial.push(Pose{item:i,angle:0.,x:r.2-b[0],y:r.0-b[1]});r.2+=w+1.06;
        }
        if !ok {break;}best=trial;rows=rs;
    }best
}

struct Listener { last:Instant, start:Instant }
impl SolutionListener for Listener {
    fn report(&mut self,_:ReportType,_:&SPSolution) {}
    fn report_phase(&mut self,p:OptimizationPhase) {emit(json!({"type":"progress","phase":format!("{:?}",p).to_lowercase(),"elapsed":self.start.elapsed().as_secs_f64()}));}
    fn report_separation_progress(&mut self,p:SeparationProgress) {
        if self.last.elapsed().as_secs_f64()>0.35 {self.last=Instant::now();emit(json!({"type":"progress","phase":"separation","iteration":p.iteration,"loss":p.min_loss,"elapsed":self.start.elapsed().as_secs_f64(),"intermediate_valid":false}));}
    }
}
fn ext_instance(input:&Input,upper:usize)->Result<ExtSPInstance> {
    let items:Vec<_>=input.pieces.iter().enumerate().map(|(i,p)|{
        let vs=if let Some(r)=p.radius {
            // Circumscribed 96-gon, never an inscribed polygon. Circle remains analytic at export.
            let r=r/(std::f64::consts::PI/96.).cos()+0.003;
            (0..96).map(|i|{let a=i as f64*std::f64::consts::TAU/96.;[r*a.cos(),r*a.sin()]}).collect()
        } else {p.vertices.as_ref().unwrap().clone()};
        json!({"id":i,"demand":p.quantity*upper.max(1),"orientation":{"rotation":{"mode":"continuous"}},"shape":{"type":"simple_polygon","data":vs}})
    }).collect();
    Ok(serde_json::from_value(json!({"name":"sa-sparrow","strip_height":input.W,"min_item_separation":1.06,"items":items}))?)
}
fn place_search(prob:&mut SPProblem,i:usize,rng:&mut Xoshiro256PlusPlus,cfg:SampleConfig)->bool {
    let l=prob.layout();let item=prob.instance().item(i);
    let ev=LBFEvaluator::new(l,item);
    if let (Some((dt,SampleEval::Clear{..})),_)=search_placement(l,item,None,ev,cfg,rng) {
        prob.place_item(SPPlacement{item_idx:i,d_transf:dt});true
    } else {false}
}

fn main()->Result<()> {
    let args:Vec<_>=std::env::args().collect();
    let input:Input=serde_json::from_slice(&std::fs::read(args.get(1).context("input path required")?)?)?;
    let budget:f64=args.get(2).map_or(Ok(110.),|s|s.parse())?;
    let seed:u64=args.get(3).map_or(Ok(42),|s|s.parse())?;
    let method=args.get(4).map_or("M4",String::as_str);
    let start=Instant::now();let end=start+Duration::from_secs_f64(budget.max(0.01));
    let mut rng=Xoshiro256PlusPlus::seed_from_u64(seed);
    let aset=input.pieces.iter().map(|p|area(p)*p.quantity as f64).sum::<f64>();
    let upper=(input.L*input.W/aset).floor() as usize;
    let per_set=input.pieces.iter().map(|p|p.quantity).sum::<usize>();
    let bbox=shelves(&input,upper,end);
    if method=="M0" {
        emit(json!({"type":"candidate","phase":"validation","solution":poses_json(&input,&bbox)}));return Ok(());
    }
    let cfg=DEFAULT_SPARROW_CONFIG;
    let importer=Importer::new(cfg.cde_config,None,None);
    let inst=import_instance(&importer,&ext_instance(&input,upper)?)?;
    let mut prob=SPProblem::new(inst.clone())?;prob.change_strip_width(input.L as f32)?;
    let set_aware=method!="no-set";
    let repair=method!="no-repair";
    let adaptive=method!="no-adaptive";
    let final_mode=method=="M4";
    let mut n=0;
    if method!="M1" && method!="M2" {
        for t in &bbox {
            let dt=ext_to_int_transformation(&DTransformation::new(t.angle as f32,(t.x as f32,t.y as f32)),&inst.item(t.item).shape_orig().pre_transform);
            prob.place_item(SPPlacement{item_idx:t.item,d_transf:dt});
        }
        if prob.layout().is_collision_free() {n=bbox.len()/per_set;} else {prob=SPProblem::new(inst.clone())?;prob.change_strip_width(input.L as f32)?;}
        // Publish the independently checked baseline even if search import conservatively rejects it.
        emit(json!({"type":"candidate","phase":"initialization","solution":poses_json(&input,&bbox)}));
    }
    let sample=SampleConfig{n_container_samples:100,n_focussed_samples:25,n_coord_descents:3};
    let mut listener=Listener{last:start,start};let mut attempts=0usize;
    let mut scores=[1.0f64;3];let mut last_improve=start;
    let mut best=prob.save();
    let areas:Vec<_>=input.pieces.iter().map(area).collect();
    let mut demand_loss=vec![0.0f64;input.pieces.len()];
    let mut reuse_failed=false;
    let mut retained_retries=0usize;
    let mut order:Vec<_>=(0..input.pieces.len()).collect();order.sort_by(|&a,&b|area(&input.pieces[b]).total_cmp(&area(&input.pieces[a])));
    while n<upper && Instant::now()<end {
        if !set_aware && attempts>0 {
            prob=SPProblem::new(inst.clone())?;prob.change_strip_width(input.L as f32)?;
        } else if !reuse_failed {prob.restore(&best);}
        let target=n+1;
        emit(json!({"type":"progress","phase":"exploration","target_sets":target,"elapsed":start.elapsed().as_secs_f64()}));
        let copies=if set_aware {1} else {target};
        let mut failed=false;
        if final_mode && !reuse_failed {order.sort_by(|&a,&b| (areas[b]*(1.0+demand_loss[b])).total_cmp(&(areas[a]*(1.0+demand_loss[a]))));}
        if method!="M2" && !reuse_failed {for _ in 0..copies {for &i in &order {for _ in 0..input.pieces[i].quantity {
            if Instant::now()>=end {failed=true;break;}
            if !place_search(&mut prob,i,&mut rng,sample) {
                if method=="M1" {failed=true;break;}
                let l=prob.layout();let item=inst.item(i);let b=l.container().outer_cd().bbox();
                if let Some(s)=UniformBBoxSampler::new(b,item,b) {prob.place_item(SPPlacement{item_idx:i,d_transf:s.sample(&mut rng)});}else{failed=true;break;}
            }
        }if failed{break;}}if failed{break;}}}
        if failed {break;}
        if method=="M1" {
            n=target;best=prob.save();report(&input,&best,n,start);continue;
        }
        if method=="M2" {
            // Original strip optimizer for each fixed target; no targeted repair/warm-start wrapper.
            let mut original_cfg=cfg;
            original_cfg.expl_cfg.separator_config.n_workers=1;
            original_cfg.cmpr_cfg.separator_config.n_workers=1;
            original_cfg.expl_cfg.time_limit=Duration::from_secs_f64((end.saturating_duration_since(Instant::now()).as_secs_f64()*0.75).max(0.001));
            original_cfg.cmpr_cfg.time_limit=Duration::from_secs_f64((end.saturating_duration_since(Instant::now()).as_secs_f64()*0.20).max(0.001));
            let mut term=BasicTerminator::new();
            // Requires a feasible start: use upstream constructor, not the overlap seed above.
            if let Ok(builder)=sparrow::optimizer::lbf::LBFBuilder::new(
                import_instance(&importer,&{
                    let mut ext=ext_instance(&input,target)?;
                    for (i,e) in ext.items.iter_mut().enumerate(){e.demand=(input.pieces[i].quantity*target) as u64;}ext
                })?,rng.clone(),sparrow::consts::LBF_SAMPLE_CONFIG)?.construct() {
                let solution=if builder.prob.strip_width()<=input.L as f32 {builder.prob.save()}else{
                    sparrow::optimizer::optimize(builder.instance.clone(),rng.clone(),&mut listener,&mut term,&original_cfg.expl_cfg,&original_cfg.cmpr_cfg,Some(&builder.prob.save()))?
                };
                if solution.strip_width()<=input.L as f32 {report(&input,&solution,target,start);n=target;}else{break;}
            } else {break;}
            continue;
        }
        let mut sep_cfg=cfg.expl_cfg.separator_config;sep_cfg.n_workers=1;sep_cfg.iter_no_imprv_limit=8;sep_cfg.strike_limit=1;
        let mut sep=Separator::new(prob,rng.clone(),sep_cfg);
        let remaining=end.saturating_duration_since(Instant::now()).as_secs_f64();
        let stagnation=last_improve.elapsed().as_secs_f64();
        let slice=if final_mode {remaining.min(1.0).min((remaining*0.35).max(0.01))} else if adaptive {(0.25+stagnation*0.3).clamp(0.25,4.0).min(remaining)} else {remaining.min(1.0)};
        let mut term=BasicTerminator::new();term.new_timeout(Duration::from_secs_f64(slice.max(0.001)));
        let (sol,ct)=sep.separate(&term,&mut listener);sep.rollback(&sol,Some(&ct));
        if ct.get_total_loss()==0.0 && sep.prob.layout().is_collision_free() {
            n=target;best=sol;last_improve=Instant::now();report(&input,&best,n,start);attempts=0;
        } else if repair && Instant::now()<end {
            // Blocking graph is the actual pairwise collision-loss matrix from Sparrow.
            let keys:Vec<_>=sep.prob.layout().placed_items().keys().collect();
            let mut ranked=keys.clone();ranked.sort_by(|&a,&b|sep.ct.get_loss(b).total_cmp(&sep.ct.get_loss(a)));
            let draw=rng.random_range(0.0..scores.iter().sum::<f64>());
            let mut op=0;let mut total=scores[0];while op<2 && draw>total{op+=1;total+=scores[op];}
            let k=if adaptive && stagnation>3. && remaining>8. {12} else {6};
            let mut selected=ranked.iter().take(k).copied().collect::<Vec<_>>();
            if op==1 {
                if let Some(&root)=ranked.first() {let idx=sep.ct.pk_idx_map[root];
                    selected=keys.iter().filter(|&&pk|sep.ct.pair_collisions[(idx,sep.ct.pk_idx_map[pk])].loss>0.).copied().take(k).collect();
                    selected.push(root);
                }
            }
            let before=sep.ct.get_total_loss();
            emit(json!({"type":"progress","phase":"repair","operator":(["bottleneck","blocking-neighbours","continuous-rotation"][op]),"selected":selected.len(),"loss":before,"elapsed":start.elapsed().as_secs_f64(),"intermediate_valid":false}));
            for pk in selected {
                if Instant::now()>=end {break;}
                let pi=&sep.prob.layout().placed_items()[pk];let item=pi.item().clone();let old=pi.d_transf();
                let b=sep.prob.layout().container().outer_cd().bbox();
                if let Some(s)=UniformBBoxSampler::new(b,&item,b) {
                    let mut dt=s.sample(&mut rng);
                    if op==2 {dt=DTransformation::new(old.rotation()+rng.random_range(-0.4..0.4),old.translation());}
                    sep.move_item(pk,dt);
                }
            }
            term.new_timeout(Duration::from_secs_f64(end.saturating_duration_since(Instant::now()).as_secs_f64().min(slice).max(0.001)));
            let (sol,ct)=sep.separate(&term,&mut listener);
            let after=ct.get_total_loss();scores[op]=0.8*scores[op]+0.2*(1.+5.*((before-after)/before.max(1e-9)).max(0.) as f64);
            if after==0.0 {sep.rollback(&sol,Some(&ct));if sep.prob.layout().is_collision_free(){n=target;best=sol;last_improve=Instant::now();report(&input,&best,n,start);attempts=0;}}
        }
        if final_mode {
            demand_loss.fill(0.0);
            let total=sep.ct.get_total_loss().max(1e-9) as f64;
            for (pk,pi) in sep.prob.layout().placed_items().iter() {
                demand_loss[pi.item().idx()]+=sep.ct.get_loss(pk) as f64/total;
            }
            reuse_failed=n<target && retained_retries<4;
            if reuse_failed {retained_retries+=1;} else {retained_retries=0;}
        }
        prob=sep.prob;
        attempts+=1;
        if attempts>30 {if !final_mode {break;} attempts=0;reuse_failed=false;retained_retries=0;}
        // Compact a bounded subset of the feasible incumbent after stagnation. Each
        // failed move is rolled back; this never commits a partial or colliding set.
        if attempts%3==0 && n>0 && Instant::now()<end {
            reuse_failed=false;retained_retries=0;
            prob.restore(&best);
            emit(json!({"type":"progress","phase":"compression","elapsed":start.elapsed().as_secs_f64()}));
            let mut keys:Vec<_>=prob.layout().placed_items().keys().collect();keys.reverse();keys.truncate(12);
            for pk in keys {
                if Instant::now()>=end {break;}
                let old=prob.remove_item(pk);
                if !place_search(&mut prob,old.item_idx,&mut rng,sample) {prob.place_item(old);}
            }
            if prob.layout().is_collision_free(){best=prob.save();}
        }
    }
    emit(json!({"type":"progress","phase":"complete","elapsed":start.elapsed().as_secs_f64(),"upper_bound":upper,"search_sets":n}));
    Ok(())
}
