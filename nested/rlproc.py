"""Run-length proc (counter run with absorbing left until all odd) with symbolic extrapolation of long runs.
proc(R) -> (T, inc, Rout), R = tuple of (digit,count) runs, normalized."""
import sys
from functools import lru_cache
from fractions import Fraction
K=7          # runs longer than K are extrapolated
PTS=(3,4,5,6,7)
STATS={'extrap':0,'fail':0}
def norm(R):
    out=[]
    for d,c in R:
        if c==0: continue
        if out and out[-1][0]==d: out[-1]=(d,out[-1][1]+c)
        else: out.append((d,c))
    return tuple(out)
def U(R):
    out=[]
    for d,c in R:
        k=(d-1)//2
        if k==0: out.append((1,c))
        else:
            for _ in range(c): out+= [(0,2*k),(1,1)]
    return norm(out)
def popfirst(R):
    d,c=R[0]
    return d, (((d,c-1),)+R[1:] if c>1 else R[1:])
def plain(R):
    if all(d%2 for d,c in R): return (0,0,R)
    x,Sp=popfirst(R)
    t1,i1,S1=proc(Sp)
    x2=x+i1
    if x2%2: return (t1,0,norm(((x2,1),)+S1))
    if x2==0: inc=2; S2=U(S1)
    else: inc=1; S2=norm(((0,x2-1),(1,1))+U(S1))
    t3,i3,S3=proc(S2)
    return (t1+1+t3,inc+i3,S3)
from tower import pow2, isH
def _p2(n): return pow2(n) if (isH(n) or n>=64) else 1<<n
def fit(ns,vals):
    """v = a + b n + C 2^(n-3), from points 3,4,5; check the rest. returns (a,b,C) or None"""
    assert tuple(ns[:3])==(3,4,5)
    v0,v1,v2=vals[:3]
    C=v2-2*v1+v0; b=3*v1-2*v0-v2; a=6*v0-7*v1+2*v2
    for n,val in zip(ns[3:],vals[3:]):
        if a+b*n+C*_p2(n-3)!=val: return None
    return a,b,C
def ev(abc,N):
    a,b,C=abc
    return a+b*N+C*_p2(N-3)
def extrap(R,idx):
    d,N=R[idx]
    outs=[]
    for n in PTS:
        outs.append(proc(norm(R[:idx]+((d,n),)+R[idx+1:])))
    incs={o[1] for o in outs}; shapes={tuple(x for x,_ in o[2]) for o in outs}
    if len(incs)!=1 or len(shapes)!=1: return None
    Tf=fit(PTS,[o[0] for o in outs])
    if Tf is None: return None
    shape=shapes.pop(); cnts=[]
    for j in range(len(shape)):
        f=fit(PTS,[o[2][j][1] for o in outs])
        if f is None: return None
        cnts.append(ev(f,N))
    if min(cnts)<=0: return None
    return (ev(Tf,N),incs.pop(),norm(tuple(zip(shape,cnts))))
_PC={}
PC_CAP=200000
def proc(R):
    v=_PC.get(R)
    if v is None:
        if len(_PC)>PC_CAP: _PC.clear()
        v=_PC[R]=_proc(R)
    return v
proc.cache_info=lambda: type('ci',(),{'currsize':len(_PC)})
USE_EXACT=True
USE_PEX=False
USE_LEVEL=True
USE_TAIL=True
STATS['exact']=0
def _proc(R):
    if USE_EXACT:
        import rlexact
        try:
            r=rlexact.rproc(R); STATS['exact']+=1; return r
        except rlexact.NotClosed: pass
    return _proc_old(R)
def _proc_old(R):
    big=[i for i,(d,c) in enumerate(R) if c>K]
    if big:
        i=max(big,key=lambda i:R[i][1])
        r=extrap(R,i)
        if r is not None: STATS['extrap']+=1; return r
        STATS['fail']+=1
    return plain(R)

def _T(R): return proc(norm(R))[0]
STATS['pex']=0; STATS['pfail']=0
def _pextrap(R,idx,mode,val):
    d,N=R[idx]; outs=[]
    for n in PTS:
        Rn=norm(R[:idx]+((d,n),)+R[idx+1:]); Tn=proc(Rn)[0]
        if mode=='b': bn=val
        elif mode=='r': bn=Tn-val
        else:
            Kc,sh,rest=val
            if not isH(sh) and n+sh<0: return None
            bn=Kc*_p2(n+sh)+rest
        if bn<0 or bn>=Tn: return None
        outs.append(partial(Rn,bn))
    incs={o[1] for o in outs}; shapes={tuple(x for x,_ in o[0]) for o in outs}
    if len(incs)!=1 or len(shapes)!=1: return None
    shape=shapes.pop(); cnts=[]
    for j in range(len(shape)):
        f=fit(PTS,[o[0][j][1] for o in outs])
        if f is None: return None
        cnts.append(ev(f,N))
    if min(cnts)<=0: return None
    return norm(tuple(zip(shape,cnts))),incs.pop()
def _scale(b,N):
    """write b = K*2^(N+s) + rest, K small int, s and rest anything independent of N; or None"""
    if isH(b):
        for e,c in b.t:
            s_=e-N
            if abs(c)>2**64: continue
            if not isH(s_) and abs(s_)>64: continue
            if isH(s_) and s_<0: continue
            rest=b-c*pow2(e)
            return (c,s_,rest)
        return None
    if isH(N) or b<=10**12: return None
    e=b.bit_length()
    for s_ in range(max(-64,e-N-64),e-N+1):
        if N+s_<0: continue
        Kc=b>>(N+s_); rest=b-(Kc<<(N+s_))
        if rest<=10**12: return (Kc,s_,rest)
        Kc+=1; rest=b-(Kc<<(N+s_))
        if -rest<=10**12: return (Kc,s_,rest)
    return None
_PP={}
def partial(R,b):
    key=(R,b)
    v=_PP.get(key)
    if v is None:
        if len(_PP)>100000: _PP.clear()
        v=_PP[key]=_partial(norm(R),b)
    return v
partial.cache_clear=lambda: _PP.clear()
def _partial(R,b):
    """state of R (left absorbing) after exactly b steps, b < T(R). returns (state, inc delivered to the left)"""
    R=norm(R)
    assert b>=0
    if b==0: return R,0
    if USE_TAIL and R and R[-1][0]==1 and len(R)>1:   # Lemma Tail: trailing ones are inert
        st,i=partial(R[:-1],b); return norm(st+(R[-1],)),i
    if USE_LEVEL and R[0][0]==1 and R[0][1]>3 and len(R)>1:
        import pexactH
        hit=pexactH.partial_ones(R[0][1],R[1:],b)
        if hit is not None: STATS['plevel']=STATS.get('plevel',0)+1; return hit
    big=[i for i,(d,c) in enumerate(R) if c>64] if USE_PEX else []
    if big:
        big.sort(key=lambda i:R[i][1],reverse=True)
        TR=proc(R)[0]; rem=TR-b
        for i in big:
            modes=[('b',b),('r',rem)]
            sc=_scale(b,R[i][1])
            if sc: modes.append(('s',sc))
            hit=None
            for mode,val in modes:
                if mode!='s' and (isH(val) or val>10**12): continue
                hit=_pextrap(R,i,mode,val)
                if hit is not None: break
            if hit is not None: STATS['pex']+=1; return hit
        STATS['pfail']+=1
    d,c=R[0]
    if d==1 and c>3:
        Q=R[1:]
        T0=_T(Q); T1=_T(((1,1),)+Q); cQ=T1-2*T0; A=T0+cQ
        # T(k)=A*2^k-cQ ; find minimal k with T(k)>b
        if A>0:
            from sym import flog2
            k=max(0,flog2(b)-flog2(A)-2) if (isH(b) or b>10**6) else 0
            while A*_p2(k)-cQ<=b: k+=1
            if k<c:
                assert _T(((1,k),)+Q)==A*_p2(k)-cQ
                st,i=partial(((1,k),)+Q,b)
                return norm(((1,c-k-1),(1+i,1))+st),0
    x,Sp=popfirst(R)
    t1,i1,S1=proc(Sp)
    if b<t1:
        st,i=partial(Sp,b); return norm(((x+i,1),)+st),0
    x2=x+i1
    if b==t1: return norm(((x2,1),)+S1),0
    assert x2%2==0
    if x2==0: inc=2; S2=U(S1)
    else: inc=1; S2=norm(((0,x2-1),(1,1))+U(S1))
    if not b-t1-1>=0:
        print('NEG',R,'b',b,'t1',t1,'diff',b-t1-1,flush=True); raise AssertionError
    st,i3=partial(S2,b-t1-1)
    return st,inc+i3
