"""closed-form extrapolation for long non-1 runs (esp. 0-runs): fit v(h)=a+b h+C 2^h, h=(n-p)/2, digits may vary too."""
from fractions import Fraction
from tower import pow2, isH
import rlproc
HS=(2,3,4,5,6,7)
def _fit(vals):
    v2,v3,v4=vals[:3]
    d1=v3-v2; d2=v4-v3; q=d2-d1
    C=(q//2)//2
    if C*4!=q: return None
    b=d1-4*C; a=v2-2*b-4*C
    for x,v in zip(HS[3:],vals[3:]):
        if a+b*x+C*2**x!=v: return None
    return a,b,C
def _ev(f,h):
    a,b,C=f
    if not isH(h) and h<200: return a+b*h+C*(1<<h)
    return a+b*h+C*pow2(h)
STATS={'z':0,'zfail':0}
def zextrap(R,idx):
    d,N=R[idx]; p=N%2
    if isH(p): p=int(p)
    outs=[]
    for h in HS:
        n=p+2*h
        outs.append(rlproc.proc(rlproc.norm(R[:idx]+((d,n),)+R[idx+1:])))
    incs={o[1] for o in outs}; lens={len(o[2]) for o in outs}
    if len(incs)!=1 or len(lens)!=1: STATS['zfail']+=1; return None
    H_=(N-p)//2
    Tf=_fit([o[0] for o in outs])
    if Tf is None: STATS['zfail']+=1; return None
    runs=[]
    for j in range(lens.pop()):
        fd=_fit([o[2][j][0] for o in outs]); fc=_fit([o[2][j][1] for o in outs])
        if fd is None or fc is None: STATS['zfail']+=1; return None
        runs.append((_ev(fd,H_),_ev(fc,H_)))
    if any(c<=0 for d_,c in runs): STATS['zfail']+=1; return None
    STATS['z']+=1
    return (_ev(Tf,H_),incs.pop(),rlproc.norm(tuple(runs)))
_old=rlproc._proc_old
def _proc_old2(R):
    big=[i for i,(d,c) in enumerate(R) if d!=1 and (isH(c) or c>rlproc.K)]
    if big:
        i=max(big,key=lambda i:R[i][1])
        r=zextrap(R,i)
        if r is not None: return r
    return _old(R)
rlproc._proc_old=_proc_old2
