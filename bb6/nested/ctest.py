import random,sys
sys.setrecursionlimit(100000)
import sym
from sym import run_budget,norm
random.seed(int(sys.argv[1])); bad=0; tot=0; J=0
for it in range(int(sys.argv[2])):
    kind=random.choice(['D','mix','D'])
    if kind=='D':
        R=[[5,1],[1,random.randint(5,40)],[2,1],[0,1],[1,random.randint(1,4)],[0,4],[1,64+random.randint(0,5)],[3,1],[1,random.randint(0,3)]]
    else:
        R=[[random.choice([3,5]),1]]+[[random.choice([0,1,1,2,3]),random.randint(1,3)] for _ in range(random.randint(2,6))]+[[1,64],[3,1],[1,2]]
    R=norm(R)
    T=None if random.random()<.5 else random.randint(1,2**random.randint(10,120))
    st=[]
    sym.CHAIN=True
    try: A=run_budget(99 if T else 3,R,T,max_ops=200000,stats=st)
    except TimeoutError: continue
    sym.CHAIN=False
    try: B=run_budget(99 if T else 3,R,T,max_ops=400000)
    except TimeoutError: continue
    tot+=1; J+=sum(1 for x in st if isinstance(x,tuple))
    if (A[0],A[1],A[2],A[3])!=(B[0],B[1],B[2],B[3]):
        bad+=1
        if bad<5: print('BAD',kind,R,T,'\n A',A[0],A[1][-8:],A[2]==B[2],'\n B',B[0],B[1][-8:])
print('tot',tot,'bad',bad,'chain jumps',J)
