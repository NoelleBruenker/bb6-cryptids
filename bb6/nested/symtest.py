import random
from sym import step, norm, flat
from msim import cstep
random.seed(2); bad=0; tot=0
for it in range(400):
    r=random.choice([3,6,9,12])
    D=[random.choice([0,0,1,1,1,2,3,4,5]) for _ in range(random.randint(0,7))]
    # plain
    rr,DD=r,list(D); T=0
    while T<4000:
        c=cstep(rr,DD)
        if c is None: break
        rr,DD=c; DD=list(DD); T+=1
    if T>=4000: continue
    # symbolic, check the trajectory passes through same bigend with same step count
    R=norm([[d,1] for d in D]); r2=r; T2=0
    while True:
        x=step(r2,R)
        if x is None: break
        r2,R,s=x; T2+=s
        if T2>T: break
    tot+=1
    if (r2,flat(R),T2)!=(rr,DD,T):
        bad+=1
        if bad<8: print('MISMATCH',r,D,'plain',rr,DD[:20],T,'sym',r2,flat(R)[:20],T2)
print('tot',tot,'bad',bad)
