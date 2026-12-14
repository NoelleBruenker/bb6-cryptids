"""Exact partial for R = 1^j Q (j>=2), via the Level lemma. Int-only version first."""
import rlproc
from rlproc import norm, proc, U, partial
from rlexact import _recompute_a
def strip1(R):
    R=norm(R); e=0
    if R and R[-1][0]==1: e=R[-1][1]; R=R[:-1]
    return R,e
def ispow2(A): return A>0 and (A&(A-1))==0
def precond(Q):
    T0=proc(Q)[0]; A=T0+1
    if not ispow2(A): return None
    t1,i1,P1=proc(norm(((1,1),)+Q))
    if t1!=2*A-1 or i1!=1: return None
    V,m1=strip1(P1)
    if not V: return None
    if _recompute_a(V)*2!=A: return None
    UV,e=strip1(U(V))
    if UV!=Q or e<1: return None
    return A,P1,m1,e
def partial_ones(j,Q,b):
    Q=norm(Q)
    pc=precond(Q)
    if pc is None or j<2: return None
    A,P1,m1,e=pc; al=A.bit_length()-1
    # beta_m = bit (al+m-1) of b, m=2..j
    beta=lambda m:(b>>(al+m-1))&1
    b1=b&(2*A-1)
    F1=partial(norm(((1,1),)+Q),b1) if b1<2*A-1 else (P1,1)
    digs=[]; tail=0
    for m in range(j,1,-1):
        lower=beta(m-1) if m-1>=2 else F1[1]
        digs.append((1-beta(m)+lower,1))
        if beta(m): tail+=e+m1+A*(2**(m-2)-1)
    st=norm(tuple(digs)+F1[0]+((1,tail),))
    return st,beta(j)
if __name__=='__main__':
    import random,sys; sys.setrecursionlimit(100000)
    rlproc.USE_PEX=False
    random.seed(1); tot=bad=skip=0
    for it in range(3000):
        Q=[]
        for _ in range(random.randint(1,4)):
            Q.append((random.choice([0,0,0,1,2,3,5]),random.randint(1,4)))
        Q,_=strip1(norm(tuple(Q)))
        if not Q: continue
        if precond(Q) is None: skip+=1; continue
        j=random.randint(2,12); R=norm(((1,j),)+Q); T=proc(R)[0]
        for _ in range(5):
            b=random.randrange(T)
            got=partial_ones(j,Q,b); want=partial(R,b); tot+=1
            if got!=want:
                bad+=1
                if bad<5: print('BAD',Q,j,b,'\n got',got,'\n want',want)
    print('tot',tot,'bad',bad,'skipQ',skip)
