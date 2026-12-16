"""Leave-one-out portfolio study using the unchanged common experimental worker.

Only this isolated process's registry / validator factory is configured. Native
source and the normal worker module on disk are not changed by the study.
"""
import sys,json
from . import upgrade_worker as base
FULL='motif,qmc,region,demand,decompose,boundary,select'
REMOVALS={'A-full':None,'A-no-motif':'motif','A-no-qmc':'qmc','A-no-region':'region',
          'A-no-demand':'demand','A-no-decompose':'decompose','A-no-boundary':'boundary',
          'A-no-cache':'cache','A-no-select':'select'}
def main():
    label=sys.argv[3]
    if label in ('B2','D0'):
        base.main();return
    nonblocking=label in ('IO0','IO1')
    if nonblocking:
        remove='cache';flags='snapshot' if label=='IO1' else ''
    else:
        if label not in REMOVALS:raise ValueError('Unknown ablation '+label)
        remove=REMOVALS[label];flags=','.join(x for x in FULL.split(',') if x!=remove)
    base.VARIANTS['E8-trial']=flags
    if remove=='cache':
        from . import prepared_validator
        class OriginalValidator:
            def __init__(self,instance):self.instance=instance
            def validate(self,solution):return base.validate(self.instance,solution)
        prepared_validator.PreparedValidator=OriginalValidator
    print(json.dumps(dict(type='configuration',ablation=label,native_flags=flags,prepared_validation=remove!='cache',nonblocking_native_incumbent=nonblocking,external_archive_gate='serialized-original-f64')),flush=True)
    # The common parent's final report retains the requested A-* label.
    sys.argv[3]='E8-trial'
    native_popen=base.subprocess.Popen
    def search_worker(args,*pos,**kwargs):
        if nonblocking and isinstance(args,(list,tuple)):args=[x for x in args if x!='--ack']
        if label=='IO1':
            from pathlib import Path
            args=list(args);args[0]=str(Path(args[0]).with_name('dam-sparrow-snapshot.exe'))
        return native_popen(args,*pos,**kwargs)
    base.subprocess.Popen=search_worker
    try:base.main()
    finally:base.subprocess.Popen=native_popen
if __name__=='__main__':main()
