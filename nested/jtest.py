import random,sys,time
sys.setrecursionlimit(100000)
import sym
from sym import run_budget,norm
from tower import pow2
random.seed(int(sys.argv[1])); bad=0; tot=0; jumps=0
for it in range(int(sys.argv[2])):
    y=random.choice([3,5,7]); kind=random.choice(['B','C','E3'])
    if kind=='B': R=[[y,1],[1,random.randint(30,200)],[0,2*random.randint(1,3)],[1,random.randint(0,3)]]
    elif kind=='C': R=[[y,1],[1,random.randint(30,200)],[2,1],[1,random.randint(0,4)],[3,1],[1,random.randint(0,4)]]
    else: R=[[y,1],[1,random.randint(10,40)],[0,2*random.randint(0,2)+1],[1,64+random.randint(0,40)],[3,1],[1,random.randint(0,3)]]
    R=norm(R)
    K=random.randint(20,150); J=random.randint(0,K-5)
    T=pow2(K)-pow2(J)+random.randint(0,50) if random.random()<.7 else random.randint(1,2**K)
    st=[]
    sym.JUMP=True
    try: A=run_budget(99,R,T,max_ops=400000,stats=st)
    except TimeoutError: continue
    sym.JUMP=False
    try: B=run_budget(99,R,T,max_ops=400000)
    except TimeoutError: continue
    tot+=1; jumps+=len(st)
    if (A[0],A[1],A[2],A[3])!=(B[0],B[1],B[2],B[3]):
        bad+=1
        if bad<5: print('BAD',kind,R,K,J,'\n A',A[1][-7:],'\n B',B[1][-7:])
print('tot',tot,'bad',bad,'jumps',jumps)
