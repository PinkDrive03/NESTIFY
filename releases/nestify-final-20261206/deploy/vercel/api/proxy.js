// Server-only proxy: solver and data remain on the user's PC. No secret in browser code.
import {setTimeout as delay} from 'node:timers/promises';
export default async function handler(req,res){
 const origin=process.env.NESTIFY_UPSTREAM_URL,token=process.env.NESTIFY_GATEWAY_TOKEN;
 if(!origin||!token)return res.status(503).json({detail:'Backend local chưa được kết nối.'});
 if(!['GET','POST'].includes(req.method))return res.status(405).end();
 const route=String(req.query.route??'');
 if(!/^[a-zA-Z0-9_./-]+$/.test(route)||route.includes('..'))return res.status(400).json({detail:'Invalid API path'});
 const url=new URL('/api/'+route,origin);
 for(const [key,value] of Object.entries(req.query))if(key!=='route')url.searchParams.set(key,String(value));
 const headers={'x-nestify-gateway':token,'content-type':'application/json'};
 const getState=async()=>{const r=await fetch(url.href.replace(/\/events(?:\?.*)?$/,''),{headers,signal:AbortSignal.timeout(15000),cache:'no-store'});if(!r.ok)throw new Error('Local job unavailable');return r.json()};
 try{
  if(req.method==='GET'&&/^jobs\/[a-f0-9]{32}\/events$/.test(route)){
   let state=await getState(),seq=0,closed=false,ended=false;const started=Date.now();res.on('close',()=>{closed=true});
   res.setHeader('Content-Type','text/event-stream');res.setHeader('Cache-Control','no-store, no-transform');res.setHeader('X-Accel-Buffering','no');res.flushHeaders();
   while(!closed&&Date.now()-started<270000){
    for(const event of state.events??[])if(event.seq>seq){seq=event.seq;if(event.type==='job-end')ended=true;res.write('data: '+JSON.stringify(event)+'\n\n')}
    if(['complete','failed','stopped'].includes(state.status)){if(!ended)res.write('data: '+JSON.stringify({type:'job-end',status:state.status})+'\n\n');break}
    res.write(': keepalive\n\n');await delay(600);state=await getState();
   }
   return res.end();
  }
  const body=req.method==='POST'?(typeof req.body==='string'?req.body:JSON.stringify(req.body??{})):undefined;
  const upstream=await fetch(url,{method:req.method,headers,body,signal:AbortSignal.timeout(20000),cache:'no-store'});
  res.statusCode=upstream.status;res.setHeader('Cache-Control','no-store');
  for(const name of ['content-type','content-disposition']){const value=upstream.headers.get(name);if(value)res.setHeader(name,value)}
  return res.end(Buffer.from(await upstream.arrayBuffer()));
 }catch{
  if(res.headersSent)return res.end();
  return res.status(503).json({detail:'Không kết nối được backend trên máy local. Hãy kiểm tra backend và tunnel.'});
 }
}
