import itertools,collections
import full
from macro import step, Gap, cfg
res=collections.Counter(); bad=[]; ex={}
tails=[[a,b] for a in range(0,5) for b in range(0,5)]+[[a] for a in range(5)]
for kind in ('PC','Aw','Yg','Dp','Xw'):
  for bits in itertools.product('01',repeat=12):
    w=''.join(bits)
    for tl in tails:
      for pre in ([], [1,1], [0,2,1]):
        ds=pre+tl; st=(kind,3,ds,w+'0010'*3)
        try: step(st); continue
        except Gap as g: gk=str(g)[:12]
        except Exception: continue
        try: nx=full.tm_to_C(cfg(*st),maxs=20000)
        except full.Halt as h: res[(kind,'HALT')]+=1; bad.append((kind,ds,w)); continue
        if nx is None: res[(kind,'noC')]+=1; continue
        dl=len(nx[2])-len(ds)
        res[(kind,dl)]+=1; ex.setdefault((kind,dl),(ds,w,nx[2],nx[3][:16]))
for k,v in sorted(res.items(),key=str): print(k,v,ex.get(k))
print('halts sample',bad[:10])
