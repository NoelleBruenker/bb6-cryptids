"""Hashlife-style memoized counter: proc(S) = run with an absorbing sentinel on the left until S is all odd."""
import sys; sys.setrecursionlimit(1000000)
from functools import lru_cache
def U(S):
    out=[]
    for d in S:
        k=(d-1)//2; out+= [0]*(2*k)+[1]
    return tuple(out)
@lru_cache(maxsize=None)
def proc(S):
    """returns (steps, inc_to_left, final S)"""
    if all(d%2 for d in S): return (0,0,S)
    x,Sp=S[0],S[1:]
    t1,i1,S1=proc(Sp)
    x2=x+i1
    if x2%2: return (t1,0,(x2,)+S1)
    # x2 even and S1 all odd: one counter step at x2
    if x2==0: inc=2; S2=U(S1)
    else: inc=1; S2=(0,)*(x2-1)+(1,)+U(S1)
    t3,i3,S3=proc(S2)
    return (t1+1+t3, inc+i3, S3)
def top_pure(r,D):
    """top-level pure count from (r,D) to bigend. returns (r,D,steps) """
    D=tuple(D); T=0
    while True:
        if not D: 
            if r==3: D=(0,0); T+=1; continue
            return r,D,T
        x,Sp=D[0],D[1:]
        t1,i1,S1=proc(Sp); T+=t1
        x2=x+i1
        if x2%2:
            D=(x2,)+S1
            # all odd: left end
            if r!=3: return r,D,T
            ks=[(d-1)//2 for d in D]
            E=[0]*(2*ks[0]+2); c=0
            for k in ks[1:]: E=E+[c+1]+[0]*(2*k); c=0
            D=tuple(E+[c+1]); T+=1; continue
        # raw step at index 0
        if x2==0:
            ks=[(d-1)//2 for d in S1]
            if ks: D=tuple([0]*(2*ks[0])+sum(([1]+[0]*(2*k) for k in ks[1:]),[])+[1])
            else: D=()
            r+=6
        else:
            D=(0,)*(x2-1)+(1,)+U(S1); r+=3
        T+=1
if __name__=='__main__':
    import random
    from msim import cstep
    random.seed(1); bad=0; tot=0
    for it in range(400):
        r=random.choice([3,6,9]); D=[random.choice([0,1,1,2,3,5]) for _ in range(random.randint(0,9))]
        rr,DD=r,list(D); n=0
        while n<200000:
            c=cstep(rr,DD)
            if c is None: break
            rr,DD=c; DD=list(DD); n+=1
        if n>=200000: continue
        a=top_pure(r,D); tot+=1
        if (a[0],list(a[1]),a[2])!=(rr,DD,n): bad+=1; print('BAD',r,D,a,(rr,DD,n))
    print('tot',tot,'bad',bad,'cache',proc.cache_info().currsize)
