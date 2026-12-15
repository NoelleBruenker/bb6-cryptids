# Like m4run, but on a macro4 Gap resolve via tm_to_macro and RECORD the literal window (new local rules to add).
import sys, runpy, full, macro, macro4, tmmacro, pickle, os
from macro import Gap, cfg
NEW={}
def step(st):
    try: return macro4.step(st)
    except Gap:
        nx,lo,hi,n=tmmacro.tm_to_macro(st)
        L,s,R=cfg(*st); o=L+R+'0'*200; p0=len(L)
        k=(s,o[p0+lo:p0],o[p0:p0+hi+1],n); NEW[k]=NEW.get(k,0)+1
        f='m4new_%d.pkl'%os.getpid(); pickle.dump(NEW,open(f,'wb'))
        return nx
full.step=step; macro.step=step
sys.argv=sys.argv[1:]
runpy.run_path(sys.argv[0], run_name='__main__')
