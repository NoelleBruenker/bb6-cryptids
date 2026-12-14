import random,time
from chain import run_pure
from sym import step,norm
random.seed(9); bad=0; tot=0; J=0
cases=[]
for a in [5,9,14]:
  for j in [1,2]:
    for B1 in [6,9]:
      cases.append([[5,1],[1,a],[2,1],[0,1],[1,j],[0,4],[1,B1],[0,2],[1,3]])
cases.append([[0,1],[5,1],[0,1],[3,1],[0,2],[2,1],[1,4],[0,4],[1,12],[0,1],[2,1],[1,9],[2,1],[0,1]])
cases.append([[0,1],[5,1],[0,1],[3,1],[0,2],[2,1],[1,4],[0,4],[1,7],[0,1],[2,1],[1,11],[2,1],[0,1]])
for R0 in cases:
    R=norm([list(x) for x in R0]); r=3
    rr,RR=r,R; n=0; t0=time.time()
    while n<4*10**5:
        x=step(rr,RR)
        if x is None: break
        rr,RR,_=x; n+=1
    if n>=4*10**5: print('plain too long',R0); continue
    a=run_pure(r,norm([list(x) for x in R0]),max_ops=4*10**5)
    tot+=1; J+=a[3]
    same=(a[0],a[1])==(rr,RR)
    if not same: bad+=1
    print('plain ops',n,'chain ops',a[2],'jumps',a[3],'OK' if same else 'BAD',flush=True)
print('tot',tot,'bad',bad)
