import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {analyseGeometry,productionPlan,impact,recommend,observedTrace,partialSheet} from '../src/decisionData.ts';
const base={order:25,stock:2,price:20000,length:6000,width:1500,setsPerSheet:10,setArea:500000,policy:'exact'};
test('exact order uses a partial last sheet and accounts for its unfilled area',()=>{
 const p=productionPlan(base);assert.equal(p.needed,3);assert.equal(p.produced,25);assert.equal(p.surplus,0);assert.equal(p.fullSheets,2);assert.equal(p.lastSheetSets,5);assert.equal(p.rawArea,27);assert.equal(p.waste,14.5);assert.equal(p.cost,540000);assert.equal(p.stockCapacity,20);assert.equal(p.fulfilled,20);assert.equal(p.shortage,1);assert.equal(p.additionalArea,9);assert.equal(p.unusedSlots,5);
});
test('full loading separates overproduction from waste',()=>{
 const p=productionPlan({...base,policy:'full'});assert.equal(p.produced,30);assert.equal(p.surplus,5);assert.equal(p.partial,false);assert.equal(p.waste,12);assert.equal(p.cost,540000);
});
test('divisible, zero-demand and zero-feasible cases avoid division by zero',()=>{
 assert.equal(productionPlan({...base,order:20}).partial,false);
 const empty=productionPlan({...base,order:0,setsPerSheet:0});assert.equal(empty.needed,0);assert.equal(empty.rawArea,0);
 const failed=productionPlan({...base,setsPerSheet:0});assert.equal(failed.needed,null);assert.equal(failed.feasible,false);assert.equal(failed.cost,null);
});
test('invalid assumptions are rejected, not coerced into cheap plans',()=>{
 assert.throws(()=>productionPlan({...base,stock:-1}));assert.throws(()=>productionPlan({...base,order:2.5}));assert.throws(()=>productionPlan({...base,setsPerSheet:1000}));assert.throws(()=>productionPlan({...base,price:Infinity}));
});
test('savings retain regressions and period estimates require declared assumptions',()=>{
 const worse=productionPlan({...base,setsPerSheet:5}),better=productionPlan(base);const result=impact(worse,better,2);
 assert.equal(result.areaSaved,-18);assert.equal(result.costSaved,-360000);assert.equal(result.monthly,-720000);assert.equal(result.yearly,-8640000);
 assert.equal(impact(productionPlan({...base,width:1600}),better,1).additionalProduction,null);
 assert.equal(impact(productionPlan({...base,price:0}),better,1).costSaved,null);
 assert.throws(()=>impact(worse,productionPlan({...base,order:24}),1));
});
test('recommendations use only actual valid options; no invented baseline',()=>{
 const metrics={valid:true,complete_sets:10,utilization:.5,waste_area:4e6,runtime:10};
 const options=[{id:'A',name:'A',metrics,plan:productionPlan(base)},{id:'B',name:'B',metrics:{...metrics,runtime:5},plan:productionPlan({...base,setsPerSheet:5})},{id:'invalid',name:'invalid',metrics:{...metrics,valid:false},plan:productionPlan({...base,setsPerSheet:12})}];
 assert.equal(recommend(options,'fabric').best.id,'A');assert.equal(recommend(options,'cost').best.id,'A');assert.equal(recommend([],'cost'),null);assert.deepEqual(recommend(options,'balance').frontier,['A','B']);
});
test('geometry rules are deterministic, quantity weighted and area bound is only a bound',()=>{
 const input={L:100,W:100,pieces:[{id:'thin',quantity:2,vertices:[[0,0],[50,0],[50,2],[0,2]]},{id:'circle',quantity:1,radius:2}]};
 const g=analyseGeometry(input);assert.equal(g.features[0].aspect,25);assert.ok(g.features[0].tags.includes('Dài hẹp'));assert.equal(g.setArea,200+4*Math.PI);assert.equal(g.upperBound,Math.floor(10000/g.setArea));assert.equal(g.features[1].convexity,1);assert.ok(Math.abs(g.features.reduce((n,f)=>n+f.share,0)-1)<1e-12);
});
test('convergence never invents a zero start or uses done time as time-to-best',()=>{
 const metric=n=>({valid:true,complete_sets:n});const points=observedTrace([{type:'best',wall_elapsed:3,metrics:metric(2)},{type:'best',wall_elapsed:7,metrics:metric(3)},{type:'done',wall_elapsed:12,metrics:metric(3)}]);assert.deepEqual(points,[{seconds:3,sets:2},{seconds:7,sets:3}]);assert.deepEqual(observedTrace([{type:'done',wall_elapsed:5,metrics:metric(2)}]),[]);
});
test('partial last sheet preserves actual original placements and complete quantities',()=>{
 const read=name=>JSON.parse(fs.readFileSync(new URL('./fixtures/'+name,import.meta.url),'utf8').replace(/^\uFEFF/,''));const input=read('btc-624-input.json'),output=read('btc-624-output.json');
 const subset=partialSheet(input,output.placements,3);assert.equal(subset.length,45);assert.equal(new Set(subset.map(p=>p.set_id)).size,3);assert.ok(subset.every(p=>output.placements.includes(p)));assert.throws(()=>partialSheet(input,output.placements,10000));
});
