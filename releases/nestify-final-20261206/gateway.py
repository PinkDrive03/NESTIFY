"""HTTPS tunnel gateway. Only authenticated /api requests reach local Nestify."""
import hmac
from pathlib import Path
import httpx
from fastapi import FastAPI,Request
from fastapi.responses import Response,JSONResponse
ROOT=Path(__file__).resolve().parent
TOKEN=(ROOT/'.runtime/gateway-token.txt').read_text().strip()
app=FastAPI(docs_url=None,redoc_url=None,openapi_url=None)
@app.api_route('/api/{path:path}',methods=['GET','POST'])
async def forward(path:str,request:Request):
    if not hmac.compare_digest(request.headers.get('x-nestify-gateway',''),TOKEN):return JSONResponse({'detail':'Unauthorized gateway request'},status_code=403)
    if path.endswith('/events'):return JSONResponse({'detail':'Use Vercel event transport'},status_code=400)
    body=await request.body()
    if len(body)>8_000_000:return JSONResponse({'detail':'Dataset limit is 8 MB'},status_code=413)
    async with httpx.AsyncClient(timeout=20) as client:
        try:r=await client.request(request.method,'http://127.0.0.1:8766/api/'+path,params=request.query_params,content=body,headers={'content-type':request.headers.get('content-type','application/json')})
        except httpx.HTTPError:return JSONResponse({'detail':'Local Nestify backend unavailable'},status_code=503)
    headers={k:v for k,v in r.headers.items() if k.lower() in ['content-type','content-disposition']};headers['cache-control']='no-store'
    return Response(r.content,status_code=r.status_code,headers=headers)
