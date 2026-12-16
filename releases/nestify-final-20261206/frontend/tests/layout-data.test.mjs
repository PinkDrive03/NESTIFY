import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {polygonArea,pieceArea,rotationDegrees,inspectLayout,componentStatus} from '../src/layoutData.ts';

test('concave area is independent of origin and winding',()=>{
 const v=[[0,0],[4,0],[4,1],[1,1],[1,4],[0,4]];
 assert.equal(polygonArea(v),7);
 assert.equal(polygonArea(v.map(([x,y])=>[x+6000,y+1500]).reverse()),7);
});
test('circle area is analytic and has no inferred orientation',()=>{
 const circle={id:'circle',quantity:1,radius:3};
 assert.equal(pieceArea(circle),9*Math.PI);
 assert.equal(rotationDegrees(circle,{set_id:1,piece_id:'circle',center:[20,30]}),null);
});
test('rotation is recovered from original ordered vertices, not an SVG bounding box',()=>{
 const p={id:'concave',quantity:1,vertices:[[0,0],[4,0],[4,1],[1,1],[1,4],[0,4]]};
 const angle=217.35*Math.PI/180;
 const vertices=p.vertices.map(([x,y])=>[5000+Math.cos(angle)*x-Math.sin(angle)*y,700+Math.sin(angle)*x+Math.cos(angle)*y]);
 const actual=rotationDegrees(p,{set_id:1,piece_id:p.id,vertices});
 assert.ok(Math.abs(actual-217.35)<1e-8);
 assert.equal(rotationDegrees(p,{set_id:1,piece_id:p.id,vertices:p.vertices.map(([x,y])=>[x,-y])}),null);
 assert.equal(rotationDegrees(p,{set_id:1,piece_id:p.id,vertices:p.vertices.map(([x,y])=>[x*1.1,y])}),null);
});
test('counts use actual set IDs, retain missing types and flag excess/unknown pieces',()=>{
 const input={L:100,W:100,pieces:[{id:'A',quantity:2,vertices:[[0,0],[2,0],[0,1]]},{id:'B',quantity:1,radius:1}]};
 const placements=[{set_id:2,piece_id:'A'},{set_id:2,piece_id:'B'},{set_id:7,piece_id:'A'},{set_id:7,piece_id:'A'},{set_id:7,piece_id:'A'},{set_id:7,piece_id:'unknown'}];
 const {sets}=inspectLayout(input,placements);
 assert.deepEqual(sets.map(s=>s.id),[2,7]);
 assert.deepEqual(sets[0].rows.map(r=>[r.pieceId,r.required,r.actual]),[['A',2,1],['B',1,1]]);
 assert.equal(sets[0].complete,false);assert.equal(sets[0].missing,true);
 assert.equal(sets[1].missing,true);assert.equal(sets[1].extra,true);
 assert.deepEqual(sets[1].rows.map(componentStatus),['Thừa','Thiếu','Ngoài input']);
});
test('empty output creates no fictional sets',()=>{
 const input={L:10,W:10,pieces:[{id:'A',quantity:1,radius:1}]};
 assert.deepEqual(inspectLayout(input,[]).sets,[]);
});
test('real BTC input and actual exported solver JSON produce the recorded complete sets',()=>{
 const read=name=>JSON.parse(fs.readFileSync(new URL('./fixtures/'+name,import.meta.url),'utf8').replace(/^\uFEFF/,''));
 const input=read('btc-624-input.json'),output=read('btc-624-output.json'),record=read('btc-624-record.json');
 const model=inspectLayout(input,output.placements);
 assert.equal(model.sets.length,record.complete_sets);
 assert.ok(model.sets.every(set=>set.complete));
 assert.equal(output.placements.length,record.complete_sets*input.pieces.reduce((n,p)=>n+p.quantity,0));
 for(let i=0;i<output.placements.length;i++){
  const placement=output.placements[i],info=model.pieces[i];assert.ok(info.type);
  if(placement.vertices){assert.notEqual(info.rotation,null);assert.ok(Math.abs(info.area-polygonArea(placement.vertices))<1e-4)}
 }
});
