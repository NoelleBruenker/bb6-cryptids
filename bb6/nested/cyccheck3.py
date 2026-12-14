import sys
import rlproc, rlexact, phirl
from tower import isH
CHK={'n':0,'ok':0,'bad':0,'nc':0}
_pp=rlproc._pextrap
def pex2(R,idx,mode,val):
    r=_pp(R,idx,mode,val)
    if r is not None:
        CHK['n']+=1
        st,inc=r
        try:
            T0,i0,F0=rlexact.rproc(R); T1,i1,F1=rlexact.rproc(st)
        except rlexact.NotClosed: CHK['nc']+=1; return r
        # recover b
        if mode=='b': b=val
        elif mode=='r': b=T0-val
        else:
            Kc,sh,rest=val; N=R[idx][1]; b=Kc*rlproc._p2(N+sh)+rest
        if T0-T1==b and F0==F1 and i0==inc+i1: CHK['ok']+=1
        else:
            CHK['bad']+=1
            if CHK['bad']<4: print('PARTIAL MISMATCH',mode,flush=True)
    return r
rlproc._pextrap=pex2
src=open('cycreal.py').read().replace("print(f'  -> ({round(time.time()-t0)}s, {STAT})',flush=True)","print(f'  -> ({round(time.time()-t0)}s, {STAT}) CHECK {CHK}',flush=True)")
exec(src)
