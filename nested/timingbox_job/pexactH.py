"""Exact partial for R = 1^j Q (j>=2) via the Level lemma; works with tower-number counts and b.
State after b steps of 1^j Q (b < A 2^j - 1, A = T(Q)+1 = 2^al):
  digits d_m (m=j..2) = 1 - beta_m + beta_{m-1}, beta_m = bit (al+m-1) of b, beta_1 := inc(F1)
  then F1 = state of 1·Q after (b mod 2A) steps, then 1^tail,
  tail = popcount(window)*(e+m1-A) + (b - b mod 2A)/2 ;  inc = beta_j
"""
import rlproc
from rlproc import norm, U, partial
from rlexact import _recompute_a, rproc, NotClosed
from tower import isH, pow2, sign, H
def _p2(n): return pow2(n)
def strip1(R):
    R=norm(R); e=0
    if R and R[-1][0]==1: e=R[-1][1]; R=R[:-1]
    return R,e
def log2exact(A):
    if isH(A):
        if len(A.t)==1 and A.t[0][1]==1: return A.t[0][0]
        return None
    if A>0 and A&(A-1)==0: return A.bit_length()-1
    return None
def xproc(R):
    try: return rproc(norm(R))
    except NotClosed: return None
_PC={}
def precond(Q):
    if Q in _PC: return _PC[Q]
    _PC[Q]=None
    p0=xproc(Q)
    if p0 is None: return None
    A=p0[0]+1; al=log2exact(A)
    if al is None: return None
    p1=xproc(((1,1),)+Q)
    if p1 is None: return None
    t1,i1,P1=p1
    if t1!=2*A-1 or i1!=1: return None
    V,m1=strip1(P1)
    if not V or V[-1][0]%2==0: return None
    if any(d%2==0 for d,_ in V): return None
    if _recompute_a(V)*2!=A: return None
    UV,e=strip1(U(V))
    if len(UV)!=len(Q) or any(d1!=d2 or c1!=c2 for (d1,c1),(d2,c2) in zip(UV,Q)) or sign(e)<1: return None
    _PC[Q]=(A,al,P1,m1,e); return _PC[Q]
def bitruns(b):
    """binary of b>=0 as runs [(bit,len)] from bit 0 upward (no trailing zero run)"""
    out=[]
    def emit(bit,L):
        if not isH(L) and L==0: return
        if out and out[-1][0]==bit: out[-1]=(bit,out[-1][1]+L)
        else: out.append((bit,L))
    def emitint(q,L):
        for k in range(L): emit((q>>k)&1,1)
    terms=sorted(b.terms(),key=lambda t:0) if isH(b) else [(0,b)]
    if isH(b): terms=list(reversed(b.terms()))   # ascending exponents
    pos=0; q=0
    for E,c in terms:
        g=E-pos
        if not isH(g) and g<=4096:
            q+=c<<g; continue
        if q>=0:
            L=q.bit_length(); emitint(q,L); emit(0,g-L); q=c
        else:
            L=(-q).bit_length(); emitint(q%(1<<L),L); emit(1,g-L); q=c-1
        pos=E
    assert q>=0
    emitint(q,q.bit_length())
    return out
def window(runs,lo,hi):
    """runs of bits in [lo,hi) (lo<=hi), zero-padded, from low to high"""
    out=[]; p=0
    def add(bit,L):
        if not isH(L) and L==0: return
        if sign(L)<0: raise AssertionError
        if out and out[-1][0]==bit: out[-1]=(bit,out[-1][1]+L)
        else: out.append((bit,L))
    for bit,L in runs:
        a=p; z=p+L; p=z
        s=a if sign(a-lo)>=0 else lo
        t=z if sign(z-hi)<=0 else hi
        if sign(t-s)>0: add(bit,t-s)
    if sign(hi-p)>0:
        s=p if sign(p-lo)>=0 else lo
        add(0,hi-s)
    return out
def runsval(runs):
    v=0; p=0
    for bit,L in runs:
        if bit: v=v+(_p2(p+L)-_p2(p))
        p=p+L
    return v
def partial_ones(j,Q,b):
    Q=norm(Q)
    if sign(j-2)<0: return None
    pc=precond(Q)
    if pc is None: return None
    A,al,P1,m1,e=pc
    rb=bitruns(b)
    b1=runsval(window(rb,0,al+1))
    F1=partial(norm(((1,1),)+Q),b1) if sign(b1-(2*A-1))<0 else (P1,1)
    W=window(rb,al+1,al+j)          # beta_2..beta_j, low to high
    W=list(reversed(W))             # top-down
    digs=[]; cnt=0
    for k,(bit,L) in enumerate(W):
        lower=W[k+1][0] if k+1<len(W) else F1[1]
        if not(not isH(L) and L==1): digs.append((1,L-1))
        digs.append((1-bit+lower,1))
        if bit: cnt=cnt+L
    tail=cnt*(e+m1-A)+(b-b1)//2
    st=norm(tuple(digs)+tuple(F1[0])+((1,tail),))
    return st,W[0][0]
if __name__=='__main__':
    import random,sys; sys.setrecursionlimit(100000)
    rlproc.USE_PEX=False
    from rlproc import proc
    random.seed(2); tot=bad=0
    for it in range(4000):
        Q=[]
        for _ in range(random.randint(1,4)):
            Q.append((random.choice([0,0,0,1,2,3,5]),random.randint(1,4)))
        Q,_=strip1(norm(tuple(Q)))
        if not Q or precond(Q) is None: continue
        j=random.randint(2,12); R=norm(((1,j),)+Q); T=proc(R)[0]
        for _ in range(5):
            b=random.randrange(T)
            got=partial_ones(j,Q,b); want=partial(R,b); tot+=1
            if got!=want:
                bad+=1
                if bad<5: print('BAD',Q,j,b,'\n got',got,'\n want',want)
    print('tot',tot,'bad',bad)
    # bitruns check
    for it in range(2000):
        x=random.randrange(1<<random.randint(1,300))
        assert runsval(bitruns(x))==x, x
    print('bitruns ok')
