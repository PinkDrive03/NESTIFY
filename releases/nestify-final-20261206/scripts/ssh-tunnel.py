"""Fallback tunnel to the existing authenticated gateway. No user SSH keys sent."""
from pathlib import Path
import re,subprocess,sys
ROOT=Path(__file__).resolve().parents[1]
runtime=ROOT/'.runtime';runtime.mkdir(exist_ok=True)
known=runtime/'localhost-run-known-hosts'
if not known.exists() or not known.stat().st_size:
    scan=subprocess.run(['ssh-keyscan','-T','10','-t','ed25519','localhost.run'],capture_output=True,timeout=30,check=True)
    known.write_bytes(scan.stdout)
fingerprint=subprocess.run(['ssh-keygen','-lf',str(known)],capture_output=True,text=True,check=True)
# Published at https://localhost.run/docs/security (verified 2026-12-16).
if 'SHA256:pG6qrBxubYfWa1Zadu/V0NUgjEDiBds/7e2xzte/QNM' not in fingerprint.stdout:
    raise SystemExit('localhost.run SSH host fingerprint changed; verification required')
command=['ssh','-T','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes',
         '-o','UserKnownHostsFile="'+known.as_posix()+'"',
         '-o','HostKeyAlgorithms=ssh-ed25519','-o','IdentitiesOnly=yes','-o','IdentityFile=none',
         '-o','ServerAliveInterval=30','-o','ServerAliveCountMax=3','-o','ExitOnForwardFailure=yes',
         '-R','80:127.0.0.1:8767','nokey@localhost.run']
startup=subprocess.STARTUPINFO();startup.dwFlags|=subprocess.STARTF_USESHOWWINDOW;startup.wShowWindow=0
with subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                      creationflags=subprocess.CREATE_NEW_CONSOLE,startupinfo=startup) as process:
    (runtime/'ssh-client.pid').write_text(str(process.pid))
    try:
        with (runtime/'ssh-tunnel-detail.log').open('ab',buffering=0) as log:
            for line in process.stdout:
                log.write(line)
                matches=re.findall(rb'https://[a-z0-9-]+\.app\.lhr\.life',line)
                if matches:(runtime/'ssh-upstream.txt').write_text(matches[-1].decode())
        sys.exit(process.wait())
    finally:
        if process.poll() is None:process.terminate()
