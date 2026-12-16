"""Reuse the frozen common CLI with an isolated ablation worker factory."""
import sys,time,os,subprocess
START=time.perf_counter()
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def main():
    python=ROOT/'.venv/Scripts/python.exe'
    if python.exists() and Path(sys.prefix).resolve()!=python.parent.parent.resolve():
        return subprocess.call([str(python),str(Path(__file__).resolve()),*sys.argv[1:]],env={**os.environ,'DAM_ORIGIN':os.environ.get('DAM_ORIGIN',str(START))})
    import dam_solver as common
    native_popen=subprocess.Popen
    def worker_factory(args,*pos,**kwargs):
        if isinstance(args,(list,tuple)) and len(args)>2 and args[1:3]==['-m','sa_sparrow.upgrade_worker']:
            args=list(args);args[2]='sa_sparrow.ablation_worker'
        return native_popen(args,*pos,**kwargs)
    # A process-local dependency injection at the existing subprocess boundary;
    # no source rewrite or replacement of any native search function.
    common.subprocess.Popen=worker_factory;common.ORIGIN=float(os.environ.get('DAM_ORIGIN',START))
    try:return common.main()
    finally:common.subprocess.Popen=native_popen
if __name__=='__main__':raise SystemExit(main())
