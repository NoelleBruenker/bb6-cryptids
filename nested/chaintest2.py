import time
from chain import run_pure
from sym import step,norm
bad=0
for K in [6,30]:
  for N in [8,9,2**20,2**20+1,2**200+5]:
    R=norm([[0,1],[5,1],[0,1],[3,1],[0,2],[2,1],[1,4],[0,4],[1,K],[0,1],[2,1],[1,N]]); r=3
    t0=time.time(); rr,RR=r,R; n=0
    while n<3*10**5:
        x=step(rr,RR)
        if x is None: break
        rr,RR,_=x; n+=1
    t1=time.time()
    try: a=run_pure(r,R,max_ops=3*10**5)
    except TimeoutError: a=None
    ok = a is not None and n<3*10**5 and (a[0],a[1])==(rr,RR)
    print('K',K,'N',N,'plain ops',n,'chain ops',a and a[2],'jumps',a and a[3],'OK' if ok else 'BAD/INCOMPLETE',round(t1-t0,1),round(time.time()-t1,1),flush=True)
