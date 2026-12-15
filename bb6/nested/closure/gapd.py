import sys,collections,random
import full
from macro import step, Gap, cfg
from lenev import W
R=collections.Counter(); EX={}
def run(st,N,lastC):
    for it in range(N):
        if st[0]=='C': lastC=st
        try: nx=step(st)
        except Gap as g:
            nx=full.tm_to_C(cfg(*st))
            if nx is None: return
            k=(str(g)[:9], len(nx[2])-len(lastC[2]))
            R[k]+=1; EX.setdefault(k,(lastC[2][-6:],st[0],st[2][-6:],nx[2][-6:]))
        st=nx
random.seed(9)
for _ in range(60):
    ds=[random.choice([1,1,1,3,3,5,7,9]) for _ in range(random.randint(1,40))]
    try: run(('P',random.choice([6,9,12,15,18,24,30]),ds,''),5000,None)
    except Exception as e: pass
sys.argv=['x','15','6','16']
import a2tree2
for j in (0,1):
  for h in range(16):
    for ws in [(),(1,),(2,),(1,2),(2,1),(3,1),(1,1,1),(5,2),(-1,1),(1,-2,2)]:
      pre='0010110'+'10'*h+''.join(W(n) if n>0 else '0010110'+'10'*(-n-1) for n in ws)+W(1)*4
      try: run(('C',3,[0]*(2*j+1),pre),60,None)
      except Exception: pass
for k,v in sorted(R.items()): print(k,v,EX[k])
