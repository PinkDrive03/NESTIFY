"""Compatibility URL only: keep one production job queue on port8766."""
from fastapi import FastAPI,Request
from fastapi.responses import RedirectResponse
app=FastAPI(docs_url=None,redoc_url=None,openapi_url=None)
@app.api_route('/{path:path}',methods=['GET','POST','HEAD'])
async def forward(path:str,request:Request):
    suffix=('?'+request.url.query) if request.url.query else ''
    return RedirectResponse('http://127.0.0.1:8766/'+path+suffix,status_code=307)
