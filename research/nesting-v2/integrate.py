"""Add the NP1 portfolio engine to the production release, keeping frozen B2 running beside it."""
from pathlib import Path

R = Path(__file__).resolve().parents[2] / 'releases/nestify-final-20261206'


def swap(path, old, new):
    text = path.read_text(encoding='utf-8')
    assert text.count(old) == 1, (path.name, old[:60], text.count(old))
    path.write_text(text.replace(old, new), encoding='utf-8', newline='')


runner = R / 'sa_sparrow/runner.py'
swap(runner, "    selected='legacy'\n", "    selected='legacy';portfolio=None\n")
swap(runner, """        if selected not in ('B2','FINAL'):raise ValueError('Unknown production engine')
        engine=ROOT/('engines/frozen-b2'+('.exe' if os.name=='nt' else '')) if selected=='B2' else ROOT/'target/release'/('da-sa-sparrow'+('.exe' if os.name=='nt' else ''))
""", """        if selected not in ('B2','FINAL','NP1'):raise ValueError('Unknown production engine')
        suffix='.exe' if os.name=='nt' else ''
        engine=ROOT/('engines/frozen-b2'+suffix) if selected in ('B2','NP1') else ROOT/'target/release'/('da-sa-sparrow'+suffix)
        if selected=='NP1':
            portfolio=ROOT/('engines/nest-portfolio'+suffix)
            if not portfolio.exists():portfolio=None
""")
text = runner.read_text(encoding='utf-8')
start = text.index("    q=queue.Queue()\n")
loop = text.index("        stream_ended=False\n", start)
text = text[:start] + """    q=queue.Queue()
    # File-backed stderr avoids deadlocks from a full stderr pipe.
    import tempfile
    # NP1 runs the portfolio beside frozen B2: every candidate from either one goes through the
    # same validator, so a portfolio failure or a weaker layout can never displace B2's result.
    commands=[cmd]
    if portfolio is not None:
        config_np1=config.get('portfolio',{})
        workers=max(1,int(os.environ.get('NESTIFY_WORKERS',0)) or min(int(config_np1.get('workers',8)),max(1,(os.cpu_count() or 2)-1)))
        commands.insert(0,[str(portfolio),cmd[1],cmd[2],cmd[3],f'--workers={workers}',f'--blocks={workers//2}',*config_np1.get('args',[])])
    with tempfile.TemporaryFile(mode='w+b') as err:
        processes=[];threads=[]
        def reader(stream):
            try:
                for line in stream:
                    try:q.put(json.loads(line))
                    except json.JSONDecodeError:pass
            finally:q.put(None)
        def read_events(queue_get):
            # One end marker arrives per engine; only the last one ends the stream.
            nonlocal running
            while True:
                item=queue_get()
                if item is not None:return item
                running-=1
                if not running:return None
        for command in commands:
            try:process=subprocess.Popen(command,cwd=ROOT,stdout=subprocess.PIPE,stderr=err,text=True,encoding='utf8',bufsize=1)
            except OSError as exc:
                if command is commands[-1] and not processes:raise
                event(dict(type='progress',phase='initialization',engine_fallback=str(exc)));continue
            processes.append(process)
            thread=threading.Thread(target=reader,args=(process.stdout,),daemon=True);thread.start();threads.append(thread)
        running=len(processes)
""" + text[loop:]
runner.write_text(text, encoding='utf-8', newline='')
swap(runner, "                try:e=q.get(timeout=min(.1,max(.001,deadline-time.perf_counter())))\n",
     "                try:e=read_events(lambda:q.get(timeout=min(.1,max(.001,deadline-time.perf_counter()))))\n")
swap(runner, "                        try:new=q.get_nowait()\n", "                        try:new=read_events(q.get_nowait)\n")
text = runner.read_text(encoding='utf-8')
start = text.index("            kill_tree(process)\n")
end = text.index("    elapsed=time.perf_counter()-start\n", start)
text = text[:start] + """            for process in processes:kill_tree(process)
            for process,thread in zip(processes,threads):
                process.wait(timeout=3)
                process.stdout.close();thread.join(timeout=.2)
        err.seek(0);error=err.read().decode('utf8',errors='replace')[-4000:]
        # A crash is reported only when no engine finished cleanly.
        codes=[process.returncode for process in processes]
        if all(code not in (0,None) for code in codes) and not timed_out and not (stop and stop.is_set()):
            engine_error=error or f'Engine exited {codes}'
""" + text[end:]
runner.write_text(text, encoding='utf-8', newline='')
swap(R / 'backend/decision.py', "config['default_engine'])!='B2':", "config['default_engine']) not in ('B2','NP1'):")
