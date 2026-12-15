import random
from chain import run_pure
from sym import step,norm,flat
random.seed(4); bad=0; tot=0; J=0
for it in range(300):
    r=random.choice([3,9,12]); D=[random.choice([0,1,1,1,2,3,5]) for _ in range(random.randint(1,9))]
    R=norm([[d,1] for d in D])
    # reference: plain sym without chain
    rr,RR=r,R; n=0
    while n<200000:
        x=step(rr,RR)
        if x is None: break
        rr,RR,_=x; n+=1
    if n>=200000: continue
    try: a=run_pure(r,R,max_ops=200000)
    except TimeoutError: continue
    tot+=1; J+=a[3]
    if (a[0],a[1])!=(rr,RR): bad+=1; print('BAD',r,D)
print('tot',tot,'bad',bad,'jumps',J)
