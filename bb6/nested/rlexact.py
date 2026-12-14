"""Proved one-pass proc (proof_proc.md) on run-length lists; counts may be tower numbers (H)."""
from tower import pow2, isH
def _p2(n): return pow2(n) if (isH(n) or n>=64) else 1<<n
class NotClosed(Exception): pass
BIG=10**5
def rproc(R):
    """R: tuple of (digit,count). returns (T, inc, F runs tuple)."""
    t=0; i=0
    S=[]          # runs of S1, front = left
    allones=True; a=None
    def prepend(d,c=1):
        nonlocal allones,a
        if S and S[0][0]==d: S[0]=(d,S[0][1]+c)
        else: S.insert(0,(d,c))
        if d==1:
            if not allones: a=a*_p2(c)
            return
        k=(d-1)//2
        if allones:
            if c!=1: raise NotClosed  # only used with c==1 for d!=1
            allones=False; a=_p2(k)
        else:
            a=a*_p2(k+1)
    def append_ones(n):
        if n==0: return
        if S and S[-1][0]==1: S[-1]=(1,S[-1][1]+n)
        else: S.append((1,n))
    def plen():   # length of all-ones S
        return sum(c for d,c in S)
    def popfirst():
        nonlocal allones,a
        d,c=S[0]
        if c==1: S.pop(0)
        else: S[0]=(d,c-1)
        # recompute a for the rest
        k=(d-1)//2
        if all(dd==1 for dd,cc in S): allones=True; a=None
        else:
            if d==1: a=a//1 if False else a  # placeholder, fixed below
            a=None; allones=False; a=_recompute_a(S)
        return d
    def one_digit(x):
        nonlocal t,i
        x2=x+i
        if x2%2: prepend(x2); i=0; return
        if x2==0:
            if allones: t+=1; i=2; return
            a0=a; d=popfirst(); t+=2*a0; append_ones(a0); i=2+d; return
        j=(x2-2)//2
        if allones:
            p=plen(); S.clear()
            if j==0: S.append((1,p+1)); t+=2; i=3; return
            S.append((1,p+_p2(j))); prepend(2*j+1); t+=_p2(j+1); i=1; return
        a0=a; t+=_p2(j+2)*a0; prepend(2*j+1); append_ones(_p2(j+1)*a0); i=1
    for x,m in reversed(R):
        if x==1 and (isH(m) or m>8):
            # first few explicitly until steady (i==1 and not allones) or passive (i even)
            done=0
            while done<4 and not (i%2==0 or (i==1 and not allones)):
                one_digit(1); done+=1
            r=m-done
            if i%2==0:
                if i==0: prepend(1,r); continue
                one_digit(1); prepend(1,r-1); continue   # i==2: becomes 3, then i=0
            # steady: i==1, not allones
            a0=a; R2=_p2(r)
            t+=4*a0*(R2-1); append_ones(2*a0*(R2-1))
            if S[0][0]==1: S[0]=(1,S[0][1]+r)
            else: S.insert(0,(1,r))
            a=a0*R2; i=1
            continue
        if isH(m) or m>BIG: raise NotClosed
        for _ in range(m): one_digit(x)
    return t,i,tuple(S)
def _recompute_a(S):
    L=[]
    for d,c in S: L.append((d,c))
    while L and L[-1][0]==1: L.pop()
    d,c=L[-1]
    K=(d-1)//2 + (c-1)*((d-1)//2+1)
    for d2,c2 in L[:-1]: K=K+c2*((d2-1)//2+1)
    return _p2(K)
if __name__=='__main__':
    import random,sys
    from fastproc import fproc
    from itertools import groupby
    random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 1); bad=0; tot=0
    for it in range(4000):
        S=[]
        for _ in range(random.randint(0,6)):
            if random.random()<0.3: S+=[1]*random.randint(5,14)
            else: S+=[random.choice([0,0,1,2,3,4,5,6])]*random.randint(1,3)
        S=tuple(S)
        from tform import T as TT
        if TT(S)>200000: continue
        f=fproc(S)
        R=tuple((d,len(list(g))) for d,g in groupby(S))
        g=rproc(R); tot+=1
        F=tuple((d,len(list(gg))) for d,gg in groupby(f[2]))
        if (f[0],f[1],F)!=g:
            bad+=1
            if bad<5: print('BAD',R,'f',f[0],f[1],F[:6],'g',g[0],g[1],g[2][:6])
    print('tot',tot,'bad',bad)
