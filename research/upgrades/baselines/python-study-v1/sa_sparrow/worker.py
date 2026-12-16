"""One isolated solve; stdout is verified JSON events, stderr is diagnostics."""
import sys,time,json

def main():
    started=time.perf_counter()
    input_path,budget,seed,method,checkpoint=sys.argv[1:]
    from .production import run,atomic_json
    remaining=float(budget)-(time.perf_counter()-started)
    if remaining<.2:return
    solution,metrics,events=run(input_path,remaining,int(seed),method,
        callback=lambda e:print(json.dumps(e,ensure_ascii=True),flush=True),checkpoint=checkpoint)
    atomic_json(str(checkpoint)+'.report.json',dict(metrics=metrics,events=events))

if __name__=='__main__':main()
