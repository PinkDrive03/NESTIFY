import {pieceArea,polygonArea} from './layoutData.ts';
import type {Input,Placement} from './layoutData.ts';
export type DecisionMetrics={valid:boolean;complete_sets:number;utilization:number;waste_area:number;runtime:number;upper_bound?:number;engine_error?:string|null;production_engine?:string;method?:string;time_limit?:number;errors?:string[]};
export type TracePoint={seconds:number;sets:number};
export function convexHull(points:number[][]){
 const sorted=[...new Map(points.map(p=>[p.join(','),p])).values()].sort((a,b)=>a[0]-b[0]||a[1]-b[1]);
 if(sorted.length<3)return sorted;
 const cross=(a:number[],b:number[],c:number[])=>(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);
 const half=(list:number[][])=>{const h:number[][]=[];for(const p of list){while(h.length>=2&&cross(h[h.length-2],h[h.length-1],p)<=0)h.pop();h.push(p)}return h};
 return [...half(sorted).slice(0,-1),...half([...sorted].reverse()).slice(0,-1)];
}
export function analyseGeometry(input:Input){
 const setArea=input.pieces.reduce((sum,p)=>sum+pieceArea(p)*p.quantity,0),sheetArea=input.L*input.W;
 const features=input.pieces.map(piece=>{
  const v=piece.vertices??[],area=pieceArea(piece),r=piece.radius;
  const w=r!==undefined?2*r:Math.max(...v.map(p=>p[0]))-Math.min(...v.map(p=>p[0]));
  const h=r!==undefined?2*r:Math.max(...v.map(p=>p[1]))-Math.min(...v.map(p=>p[1]));
  const convexity=r!==undefined?1:Math.min(1,area/polygonArea(convexHull(v)));
  const aspect=Math.max(w,h)/Math.min(w,h),share=area*piece.quantity/setArea;
  const tags:string[]=[];
  if(aspect>=5)tags.push('Dài hẹp');if(convexity<.85)tags.push('Lõm rõ');if(v.length>=80)tags.push('Nhiều đỉnh');if(area/setArea>=.15)tags.push('Mảnh lớn');if(area/setArea<=.02)tags.push('Mảnh nhỏ');
  return {id:piece.id,quantity:piece.quantity,area,share,width:w,height:h,aspect,convexity,concavity:1-convexity,vertices:v.length,circle:r!==undefined,tags,indicators:Number(aspect>=5)+Number(convexity<.85)+Number(v.length>=80)+Number(area/setArea>=.15)};
 });
 return {setArea,sheetArea,upperBound:Math.floor(sheetArea/setArea),piecesPerSet:input.pieces.reduce((n,p)=>n+p.quantity,0),features,bottlenecks:features.filter(f=>f.indicators>0).sort((a,b)=>b.indicators-a.indicators||b.share-a.share)};
}
export type Policy='exact'|'full';
export type PlanInput={order:number;stock:number;price:number;length:number;width:number;setsPerSheet:number;setArea:number;policy:Policy};
export function productionPlan(p:PlanInput){
 for(const [key,value] of Object.entries(p))if(key!=='policy'&&(typeof value!=='number'||!Number.isFinite(value)||value<0))throw new Error('Thông số kế hoạch phải hữu hạn và không âm.');
 for(const value of [p.order,p.stock,p.setsPerSheet])if(!Number.isSafeInteger(value))throw new Error('Đơn hàng, tồn kho và bộ/tấm phải là số nguyên.');
 if(p.length<=0||p.width<=0||p.setArea<=0)throw new Error('Diện tích và kích thước phải dương.');
 const sheetArea=p.length*p.width/1e6,setArea=p.setArea/1e6,n=p.setsPerSheet;
 if(n*setArea>sheetArea+1e-8)throw new Error('Số bộ vượt giới hạn diện tích của tấm.');
 const feasible=p.order===0||n>0,needed=feasible?(p.order===0?0:Math.ceil(p.order/n)):null;
 const produced=needed===null?0:p.policy==='full'?needed*n:p.order;
 const rawArea=needed===null?null:needed*sheetArea,waste=rawArea===null?null:Math.max(0,rawArea-produced*setArea);
 const remainder=n>0?p.order%n:0,partial=p.policy==='exact'&&remainder>0;
 const stockCapacity=p.stock*n,fulfilled=Math.min(p.order,stockCapacity),shortage=needed===null?null:Math.max(0,needed-p.stock);
 return {...p,feasible,sheetArea,needed,produced,surplus:Math.max(0,produced-p.order),partial,lastSheetSets:needed?partial?remainder:n:0,fullSheets:needed===null?0:needed-(partial?1:0),rawArea,waste,cost:rawArea===null?null:rawArea*p.price,costPerOrdered:p.order>0&&rawArea!==null?rawArea*p.price/p.order:null,stockCapacity,fulfilled,fulfillment:p.order>0?fulfilled/p.order:1,shortage,additionalArea:shortage===null?null:shortage*sheetArea,unusedSlots:needed===null?0:needed*n-produced,remainingStockSheets:needed===null?0:Math.max(0,p.stock-needed)};
}
export type Plan=ReturnType<typeof productionPlan>;
export function impact(final:Plan,baseline:Plan,monthlyOrders:number){
 if(!Number.isInteger(monthlyOrders)||monthlyOrders<0)throw new Error('Số đơn mỗi tháng phải là số nguyên không âm.');
 if(final.order!==baseline.order||final.policy!==baseline.policy)throw new Error('Chỉ so sánh cùng đơn hàng và chính sách sản xuất.');
 const areaSaved=final.rawArea!==null&&baseline.rawArea!==null?baseline.rawArea-final.rawArea:null;
 const costSaved=final.price>0&&baseline.price>0&&final.cost!==null&&baseline.cost!==null?baseline.cost-final.cost:null;
 const wasteSaved=final.waste!==null&&baseline.waste!==null?baseline.waste-final.waste:null;
 return {areaSaved,costSaved,wasteSaved,wasteReduction:baseline.waste&&wasteSaved!==null?wasteSaved/baseline.waste:null,monthly:costSaved===null?null:costSaved*monthlyOrders,quarterly:costSaved===null?null:costSaved*monthlyOrders*3,yearly:costSaved===null?null:costSaved*monthlyOrders*12,additionalProduction:final.length===baseline.length&&final.width===baseline.width?final.stock*(final.setsPerSheet-baseline.setsPerSheet):null};
}
export type Option={id:string;name:string;metrics:DecisionMetrics;plan:Plan};
export type Goal='fabric'|'cost'|'output'|'balance';
export function recommend(options:Option[],goal:Goal){
 const eligible=options.filter(o=>o.metrics.valid&&!o.metrics.engine_error&&o.plan.feasible&&o.plan.needed!==null&&o.plan.setsPerSheet>0&&o.plan.order>0);
 if(!eligible.length)return null;
 const minArea=Math.min(...eligible.map(o=>o.plan.rawArea!)),maxArea=Math.max(...eligible.map(o=>o.plan.rawArea!));
 const minTime=Math.min(...eligible.map(o=>o.metrics.runtime)),maxTime=Math.max(...eligible.map(o=>o.metrics.runtime));
 const score=(o:Option)=>goal==='fabric'?o.plan.rawArea!:goal==='cost'&&eligible.every(x=>x.plan.price>0)?o.plan.cost!:goal==='output'?-o.plan.fulfillment:goal==='balance'?.5*(maxArea===minArea?0:(o.plan.rawArea!-minArea)/(maxArea-minArea))+.5*(maxTime===minTime?0:(o.metrics.runtime-minTime)/(maxTime-minTime)):o.plan.rawArea!;
 const ordered=[...eligible].sort((a,b)=>score(a)-score(b)||a.plan.rawArea!-b.plan.rawArea!||a.metrics.runtime-b.metrics.runtime||a.id.localeCompare(b.id));
 const frontier=eligible.filter(a=>!eligible.some(b=>b.id!==a.id&&b.plan.rawArea!<=a.plan.rawArea!&&b.metrics.runtime<=a.metrics.runtime&&(b.plan.rawArea!<a.plan.rawArea!||b.metrics.runtime<a.metrics.runtime)));
 return {best:ordered[0],score:score(ordered[0]),frontier:frontier.map(o=>o.name),missingPrice:eligible.some(o=>o.plan.price<=0),goal};
}
export function observedTrace(events:{type?:string;wall_elapsed?:number;metrics?:DecisionMetrics}[]):TracePoint[]{
 const result:TracePoint[]=[];
 for(const e of events){if(e.type!=='best'||!e.metrics?.valid||!Number.isFinite(e.wall_elapsed)||e.wall_elapsed!<0||e.metrics.complete_sets<1)continue;
  if(result.length&&(e.metrics.complete_sets<=result[result.length-1].sets||e.wall_elapsed!<result[result.length-1].seconds))continue;
  result.push({seconds:e.wall_elapsed!,sets:e.metrics.complete_sets});
 }return result;
}
export function samePieces(a:Input,b:Input){return JSON.stringify(a.pieces)===JSON.stringify(b.pieces)}
export function partialSheet(input:Input,placements:Placement[],count:number){
 if(!Number.isInteger(count)||count<0)throw new Error('Số bộ trên tấm cuối phải nguyên và không âm.');
 // Keep complete sets only, preserving every original placement/vertex byte value.
 const counts=new Map<number,Map<string,number>>();
 for(const p of placements){if(!counts.has(p.set_id))counts.set(p.set_id,new Map());const row=counts.get(p.set_id)!;row.set(p.piece_id,(row.get(p.piece_id)??0)+1)}
 const ids=[...counts].filter(([,row])=>row.size===input.pieces.length&&input.pieces.every(p=>row.get(p.id)===p.quantity)).map(([id])=>id).sort((a,b)=>a-b);
 if(count>ids.length)throw new Error('Không đủ bộ hoàn chỉnh trong kết quả gốc.');
 const keep=new Set(ids.slice(0,count));return placements.filter(p=>keep.has(p.set_id));
}
