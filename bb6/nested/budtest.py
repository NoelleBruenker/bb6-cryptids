import random,time
from sym import run_budget,norm,flat
from msim import cstep
random.seed(3); bad=0
for it in range(300):
    r=random.choice([3,6,9]); D=[random.choice([0,1,1,2,3]) for _ in range(random.randint(1,8))]
    t=random.randint(0,600)
    rr,DD=r,list(D); u=0; big=False
    for _ in range(t):
        c=cstep(rr,DD)
        if c is None: big=True; break
        rr,DD=c; DD=list(DD); u+=1
    a=run_budget(r,norm([[d,1] for d in D]),t)
    if (a[0],flat(a[1]),a[2],a[3])!=(rr,DD,u,big): bad+=1; print('X',r,D,t)
print('bad',bad)
# speed: 1^2690 2 0 with budget 2^2000
R=[[1,1],[1,2690],[2,1],[0,1]]
t0=time.time(); a=run_budget(15,norm(R),2**2000+12345)
print('ops',a[4],'used bits',a[2].bit_length(),'runs',len(a[1]),round(time.time()-t0,2),'s')
