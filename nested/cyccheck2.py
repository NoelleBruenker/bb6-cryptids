import sys
import rlproc, rlexact
from tower import isH
CHK={'n':0,'ok':0,'bad':0,'nc':0}
_ex=rlproc.extrap
def extrap2(R,idx):
    r=_ex(R,idx)
    if r is not None:
        CHK['n']+=1
        try: g=rlexact.rproc(R)
        except rlexact.NotClosed: CHK['nc']+=1; return r
        if g==r: CHK['ok']+=1
        else:
            CHK['bad']+=1
            if CHK['bad']<4: print('MISMATCH',[(d,str(c)[:30]) for d,c in R][:10],'\n  ex',str(r)[:300],'\n  pr',str(g)[:300],flush=True)
    return r
rlproc.extrap=extrap2
src=open('cycreal.py').read().replace("print(f'  -> ({round(time.time()-t0)}s, {STAT})',flush=True)","print(f'  -> ({round(time.time()-t0)}s, {STAT}) CHECK {CHK}',flush=True)")
exec(src)
