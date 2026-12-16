"""Start this PC's services, reconnect HTTPS tunnel and deploy frontend only."""
import argparse,json,os,re,secrets,shutil,subprocess,sys,time,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
RUNTIME=ROOT/'.runtime'

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--scope',default='ngchieu');parser.add_argument('--project',default='nestify');parser.add_argument('--tunnel',choices=['cloudflare','localhost-run'],default='cloudflare');parser.add_argument('--skip-verify',action='store_true');args=parser.parse_args()
    if not args.skip_verify:subprocess.run([sys.executable,str(ROOT/'scripts/verify-release.py')],check=True,cwd=ROOT)
    RUNTIME.mkdir(exist_ok=True)
    tokenfile=RUNTIME/'gateway-token.txt'
    if not tokenfile.exists():tokenfile.write_text(secrets.token_urlsafe(48))
    token=tokenfile.read_text().strip()
    def request(url,headers=None):
        with urllib.request.urlopen(urllib.request.Request(url,headers=headers or {}),timeout=20 if url.startswith('https://') else 5) as response:return json.load(response)
    def start(command,label):
        with (RUNTIME/(label+'.stdout.log')).open('ab') as log:
            process=subprocess.Popen(command,cwd=ROOT,stdout=log,stderr=log,creationflags=subprocess.CREATE_NO_WINDOW)
        (RUNTIME/(label+'.pid')).write_text(str(process.pid));return process
    try:
        health=request('http://127.0.0.1:8766/api/health')
        if health.get('release_version')!=json.loads((ROOT/'release.json').read_text())['version']:raise RuntimeError('Port 8766 belongs to another application')
    except urllib.error.URLError:
        start([sys.executable,'-m','uvicorn','backend.app:app','--host','127.0.0.1','--port','8766'],'backend')
        for _ in range(40):
            time.sleep(.25)
            try:request('http://127.0.0.1:8766/api/health');break
            except urllib.error.URLError:continue
        else:raise RuntimeError('Backend failed to start; inspect .runtime/backend.stdout.log')
    try:request('http://127.0.0.1:8765/api/health')
    except urllib.error.URLError:
        start([sys.executable,'-m','uvicorn','backend.local_alias:app','--host','127.0.0.1','--port','8765'],'local-alias')
    try:request('http://127.0.0.1:8767/api/health',{'x-nestify-gateway':token})
    except urllib.error.HTTPError:raise RuntimeError('Port 8767 has a different gateway; inspect before restarting')
    except urllib.error.URLError:
        start([sys.executable,'-m','uvicorn','gateway:app','--host','127.0.0.1','--port','8767'],'gateway')
        # A cold Windows/OneDrive start can take longer than a fixed two seconds.
        for _ in range(120):
            try:request('http://127.0.0.1:8767/api/health',{'x-nestify-gateway':token});break
            except urllib.error.HTTPError:raise RuntimeError('Gateway rejected authentication; inspect .runtime/gateway.stdout.log')
            except urllib.error.URLError:time.sleep(.5)
        else:raise RuntimeError('Gateway failed to start; inspect .runtime/gateway.stdout.log')
    alternate=None
    if args.tunnel=='localhost-run':
        hostfile=RUNTIME/'ssh-upstream.txt'
        if hostfile.exists():
            try:request(hostfile.read_text().strip()+'/api/health',{'x-nestify-gateway':token});alternate=hostfile.read_text().strip()
            except (urllib.error.URLError,TimeoutError):pass
        if not alternate:
            start([sys.executable,str(ROOT/'scripts/ssh-tunnel.py')],'ssh-tunnel')
            for _ in range(60):
                time.sleep(1)
                if not hostfile.exists():continue
                try:request(hostfile.read_text().strip()+'/api/health',{'x-nestify-gateway':token});alternate=hostfile.read_text().strip();break
                except (urllib.error.URLError,TimeoutError):continue
            if not alternate:raise RuntimeError('SSH tunnel unavailable; inspect .runtime/ssh-tunnel-detail.log')
    cloud=ROOT/'.tools/cloudflared-windows-amd64.exe'
    if not alternate and not cloud.is_file():raise RuntimeError('Bundled cloudflared is missing')
    upstream=alternate
    logfile=RUNTIME/'cloudflared.log'
    if not upstream and logfile.exists():
        matches=re.findall(r'https://[a-z0-9-]+\.trycloudflare\.com',logfile.read_text(errors='replace'))
        if matches:
            try:
                request(matches[-1]+'/api/health',{'x-nestify-gateway':token});upstream=matches[-1]
            except (urllib.error.URLError,TimeoutError):pass
    if not upstream:
        # A fresh log prevents an old hostname being reused after a reboot.
        logfile=RUNTIME/('cloudflared-'+str(time.time_ns())+'.log')
        start([str(cloud),'tunnel','--url','http://127.0.0.1:8767','--no-autoupdate','--protocol','http2','--logfile',str(logfile)],'tunnel')
        for _ in range(90):
            time.sleep(1)
            text=logfile.read_text(errors='replace') if logfile.exists() else ''
            matches=re.findall(r'https://[a-z0-9-]+\.trycloudflare\.com',text)
            if matches:
                try:request(matches[-1]+'/api/health',{'x-nestify-gateway':token});upstream=matches[-1];break
                except (urllib.error.URLError,TimeoutError):continue
        if not upstream:raise RuntimeError('Tunnel unavailable; inspect .runtime/tunnel.stdout.log')
        (RUNTIME/'cloudflared.log').write_text(logfile.read_text())
    env=dict(os.environ)
    node=Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/node/bin'
    if node.exists():env['PATH']=str(node)+os.pathsep+env['PATH']
    cli=shutil.which('vercel',path=env['PATH'])
    pnpm=shutil.which('pnpm',path=env['PATH']) or str(Path.home()/'.cache/codex-runtimes/codex-primary-runtime/dependencies/bin/fallback/pnpm.cmd')
    command=[cli] if cli else [pnpm,'dlx','vercel@68.6.0']
    def vercel(arguments,stdin=None,allow_failure=False):
        p=subprocess.run(command+arguments,cwd=ROOT/'deploy/vercel',env=env,input=stdin,text=True,capture_output=True,encoding='utf8',errors='replace')
        # Never echo the gateway secret or Vercel OIDC values.
        safe=(p.stdout+'\n'+p.stderr).replace(token,'[redacted]')
        if p.returncode and not allow_failure:raise RuntimeError(safe[-2500:])
        return p.returncode,safe
    vercel(['link','--yes','--project',args.project,'--scope',args.scope])
    for name,value in [('NESTIFY_UPSTREAM_URL',upstream),('NESTIFY_GATEWAY_TOKEN',token)]:
        options=['--sensitive'] if name=='NESTIFY_GATEWAY_TOKEN' else []
        code,_=vercel(['env','update',name,'--environment','production','--yes','--scope',args.scope]+options,value+'\n',True)
        if code:vercel(['env','add',name,'--environment','production','--yes','--scope',args.scope]+options,value+'\n')
    _,result=vercel(['--prod','--yes','--scope',args.scope])
    (RUNTIME/'deploy-result.txt').write_text(result,encoding='utf8')
    urls=re.findall(r'https://[a-zA-Z0-9.-]+\.vercel\.app',result)
    if not urls:raise RuntimeError('Deployment returned no URL; inspect .runtime/deploy-result.txt')
    public=urls[-1];health=request(public+'/api/health')
    (RUNTIME/'connection.json').write_text(json.dumps({'frontend':public,'upstream':upstream,'health':health},indent=2))
    print('Connected:',public,'| engine:',health['production_engine'])
    print('Keep this PC awake and backend/gateway/tunnel running. Quick Tunnel has no uptime guarantee.')

if __name__=='__main__':main()
