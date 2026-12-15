import random,sys
from sym import run_budget,norm,step
import sym
random.seed(int(sys.argv[1])); bad=0; tot=0; usedp=0
sym.PARTIAL_MIN=int(sys.argv[3])
orig_partial=sym.partial
calls=[0]
def wrapped(*a,**k):
    calls[0]+=1; return orig_partial(*a,**k)
sym.partial=wrapped
for it in range(int(sys.argv[2])):
    kind=random.choice(['B','C','E3','mix'])
    y=random.choice([3,5,7])
    if kind=='B': R=[[y,1],[1,random.randint(2,9)],[0,2*random.randint(1,3)],[1,random.randint(0,3)]]
    elif kind=='C': R=[[y,1],[1,random.randint(1,9)],[2,1],[1,random.randint(0,4)],[3,1],[1,random.randint(0,4)]]
    elif kind=='E3': R=[[y,1],[1,random.randint(2,7)],[0,2*random.randint(0,2)+1],[1,64+random.randint(0,3)],[3,1],[1,random.randint(0,3)]]
    else: R=[[y,1]]+[[random.choice([0,1,1,2,3]),1] for _ in range(random.randint(2,7))]+[[1,64],[3,1],[1,2]]
    R=norm(R); r=99
    # total cost to suffix-done via accelerated (cap)
    # pick random t
    # reference: unaccelerated stepping for t steps is impossible for huge t; instead compare partial(t1+t2) vs partial(t1) then t2
    # and for small cases compare with plain stepping
    T=random.randint(1,2**random.randint(5,20))
    sym.PARTIAL_MIN=int(sys.argv[3])
    try:
        A=run_budget(r,R,T)
    except Exception as ex:
        print('ERR',kind,R,T,repr(ex)[:200]); bad+=1; continue
    # reference: plain cstep-level small stepping via sym with no partial (PARTIAL_MIN huge) -> uses single-step fallback
    sym.PARTIAL_MIN=10**100
    try:
        Bv=run_budget(r,R,T,max_ops=300000)
    except TimeoutError: continue
    tot+=1
    if (A[0],A[1],A[2],A[3])!=(Bv[0],Bv[1],Bv[2],Bv[3]):
        bad+=1
        if bad<6: print('BAD',kind,R,T,'\n A',A[1][-6:],A[2],A[3],'\n B',Bv[1][-6:],Bv[2],Bv[3])
print('tot',tot,'bad',bad,'partial calls',calls[0])
