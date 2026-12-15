import sys
import rlproc, phirl
from tower import isH
CHK={'big':0,'ok':0,'bad':0,'skip':0}
_ex=rlproc.extrap
def extrap2(R,idx):
    r=_ex(R,idx)
    if r is not None:
        N=R[idx][1]
        if isH(N) or N>10**6:
            CHK['big']+=1
            p=phirl.Phi(R)
            if p is None: CHK['skip']+=1
            elif p==r[0]: CHK['ok']+=1
            else:
                CHK['bad']+=1
                if CHK['bad']<4: print('T MISMATCH',[(d,str(c)[:40]) for d,c in R][:12],flush=True)
    return r
rlproc.extrap=extrap2
src=open('cycreal.py').read().replace("print(f'  -> ({round(time.time()-t0)}s, {STAT})',flush=True)","print(f'  -> ({round(time.time()-t0)}s, {STAT}) CHECK {CHK}',flush=True)")
exec(src)
