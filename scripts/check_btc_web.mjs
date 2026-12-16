// Execute the publicly served analysis worker without changing its code.
// The adapter checks submitted rigidity separately and maps rigid placements to
// the demo's centroid/radius UI coordinates. This is not a submission-checker CLI.
import fs from 'node:fs';
import vm from 'node:vm';
import crypto from 'node:crypto';
const [inputPath,solutionPath,workerPath='research/sources/layoutAnalysis.worker.js']=process.argv.slice(2);
if(!inputPath||!solutionPath)throw new Error('Usage: node scripts/check_btc_web.mjs input.json solution.json [worker.js]');
const input=JSON.parse(fs.readFileSync(inputPath,'utf8').replace(/^\uFEFF/,''));
const solution=JSON.parse(fs.readFileSync(solutionPath,'utf8'));
const code=fs.readFileSync(workerPath,'utf8');const hash=crypto.createHash('sha256').update(code).digest('hex');
const centroid=v=>{let a=0,x=0,y=0;for(let i=0;i<v.length;i++){const p=v[i],q=v[(i+1)%v.length];const k=p[0]*q[1]-q[0]*p[1];a+=k;x+=(p[0]+q[0])*k;y+=(p[1]+q[1])*k}return [x/(3*a),y/(3*a)]};
const pieces=input.pieces.map(p=>({...p,count:p.quantity,polygon:p.vertices??Array.from({length:128},(_,i)=>[p.radius*Math.cos(i*Math.PI/64),p.radius*Math.sin(i*Math.PI/64)]),...(p.radius?{circleRadius:p.radius}:{})}));
const items=solution.placements.map((p,i)=>{
 const orig=pieces.find(t=>t.id===p.piece_id);if(!orig)throw new Error('Unknown piece');
 if(p.center){return {uid:String(i),piece:p.piece_id,kit:p.set_id,x:p.center[0]-orig.radius,y:p.center[1]-orig.radius,rot:0}}
 const v=orig.vertices,q=p.vertices;if(!q||v.length!==q.length)throw new Error('Vertex count mismatch');
 const mean=a=>a.reduce((s,p)=>[s[0]+p[0]/a.length,s[1]+p[1]/a.length],[0,0]);
 const a=mean(v),b=mean(q);let real=0,imag=0;
 for(let k=0;k<v.length;k++){const x=v[k][0]-a[0],y=v[k][1]-a[1],u=q[k][0]-b[0],w=q[k][1]-b[1];real+=x*u+y*w;imag+=x*w-y*u}
 const angle=Math.atan2(imag,real),c=Math.cos(angle),s=Math.sin(angle);const tx=b[0]-c*a[0]+s*a[1],ty=b[1]-s*a[0]-c*a[1];
 const residual=Math.max(...v.map(([x,y],k)=>Math.hypot(tx+c*x-s*y-q[k][0],ty+s*x+c*y-q[k][1])));
 if(residual>1e-6)throw new Error('Non-rigid submitted polygon');
 const g=centroid(v),r=Math.max(...v.map(p=>Math.hypot(p[0]-g[0],p[1]-g[1])));
 return {uid:String(i),piece:p.piece_id,kit:p.set_id,x:tx+c*g[0]-s*g[1]-r,y:ty+s*g[0]+c*g[1]-r,rot:((angle*180/Math.PI)%360+360)%360};
});
let result;const self={postMessage:r=>{result=r},onmessage:null};
const context=vm.createContext({self});vm.runInContext(code,context,{timeout:10000});
const problem={L:input.L,W:input.W,g:1,pieces};context.message={data:{seq:1,problemId:1,problem,sources:[{name:'BTC input',pieces}],items,cutItems:[]}};
vm.runInContext('self.onmessage(message)',context,{timeout:30000});
console.log(JSON.stringify({checker:'BTC publicly served web analysis worker + rigidity adapter',worker_sha256:hash,official_submission_checker:false,...result},null,2));
if(!result?.result?.valid)process.exitCode=1;
