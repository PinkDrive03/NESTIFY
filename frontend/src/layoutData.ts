/** Read-only inspection of the original input and placement JSON. */
export type Piece={id:string;quantity:number;vertices?:number[][];radius?:number};
export type Input={L:number;W:number;pieces:Piece[]};
export type Placement={set_id:number;piece_id:string;vertices?:number[][];center?:number[]};
export type ComponentRow={pieceId:string;required:number;actual:number;unknown:boolean};
export type SetCheck={id:number;rows:ComponentRow[];required:number;actual:number;missing:boolean;extra:boolean;complete:boolean};
export const pieceColors=['#5478cb','#8c77d7','#55b7cf','#9b9cdd','#d795b0','#c9b257','#6770b9','#9abde0'];
export function colorAt(index:number){return pieceColors[index]??`hsl(${Math.round(index*137.508)%360} 48% 53%)`}
export function polygonArea(vertices:number[][]){
 if(vertices.length<3)return 0;
 // Translate first to reduce cancellation for polygons far from the origin.
 const [ox,oy]=vertices[0];let area=0;
 for(let i=0;i<vertices.length;i++){const p=vertices[i],q=vertices[(i+1)%vertices.length];area+=(p[0]-ox)*(q[1]-oy)-(q[0]-ox)*(p[1]-oy)}
 return Math.abs(area)/2;
}
export function pieceArea(piece:Piece):number{return piece.radius!==undefined?Math.PI*piece.radius**2:polygonArea(piece.vertices??[])}
/** Angle in degrees, inferred only when ordered vertices fit a rigid rotation.
 * This display calculation neither validates nor changes a submitted solution.
 */
export function rotationDegrees(piece:Piece|undefined,placement:Placement):number|null{
 const v=piece?.vertices,q=placement.vertices;
 if(piece?.radius!==undefined||!v||!q||v.length!==q.length||v.length<3)return null;
 const mean=(a:number[][])=>a.reduce((s,p)=>[s[0]+p[0]/a.length,s[1]+p[1]/a.length],[0,0]);
 const a=mean(v),b=mean(q);let real=0,imag=0,energy=0;
 for(let i=0;i<v.length;i++){const x=v[i][0]-a[0],y=v[i][1]-a[1],u=q[i][0]-b[0],w=q[i][1]-b[1];real+=x*u+y*w;imag+=x*w-y*u;energy+=x*x+y*y}
 if(!Number.isFinite(real+imag)||energy===0)return null;
 const angle=Math.atan2(imag,real),c=Math.cos(angle),s=Math.sin(angle);
 for(let i=0;i<v.length;i++){
  const x=v[i][0]-a[0],y=v[i][1]-a[1];
  if(Math.hypot(b[0]+c*x-s*y-q[i][0],b[1]+s*x+c*y-q[i][1])>1e-6)return null;
 }
 const degrees=(angle*180/Math.PI+360)%360;
 return degrees>360-1e-8||degrees<1e-8?0:degrees;
}
export function inspectLayout(input:Input,placements:Placement[]){
 const types=new Map(input.pieces.map((piece,index)=>[piece.id,{piece,index,area:pieceArea(piece)}]));
 const counts=new Map<number,Map<string,number>>();
 for(const placement of placements){let set=counts.get(placement.set_id);if(!set){set=new Map();counts.set(placement.set_id,set)}set.set(placement.piece_id,(set.get(placement.piece_id)??0)+1)}
 const sets:SetCheck[]=[...counts].sort(([a],[b])=>a-b).map(([id,actual])=>{
  const rows:ComponentRow[]=input.pieces.map(p=>({pieceId:p.id,required:p.quantity,actual:actual.get(p.id)??0,unknown:false}));
  for(const [pieceId,count] of actual)if(!types.has(pieceId))rows.push({pieceId,required:0,actual:count,unknown:true});
  const missing=rows.some(row=>row.actual<row.required),extra=rows.some(row=>row.actual>row.required);
  return {id,rows,required:rows.reduce((n,r)=>n+r.required,0),actual:rows.reduce((n,r)=>n+r.actual,0),missing,extra,complete:!missing&&!extra};
 });
 const setIndices=new Map(sets.map((set,index)=>[set.id,index]));
 const pieces=placements.map(p=>{const type=types.get(p.piece_id);return {type,area:type?.area??(p.vertices?polygonArea(p.vertices):null),rotation:rotationDegrees(type?.piece,p)}});
 return {types,sets,setIndices,pieces};
}
export function componentStatus(row:ComponentRow){return row.unknown?'Ngoài input':row.actual<row.required?'Thiếu':row.actual>row.required?'Thừa':'Đủ'}
export function setStatus(set:SetCheck){return set.complete?'Đủ thành phần':set.missing&&set.extra?'Thiếu / thừa':set.missing?'Thiếu':'Thừa'}
