import itertools,collections,random
import full
from macro import step, Gap, cfg
W=lambda n:'00'+'10'*n
X=lambda j:'0010110'+'10'*j
random.seed(1); wins=set()
toks=[W(n) for n in range(1,9)]+[X(j) for j in range(4)]
for _ in range(20000):
    s=''.join(random.choice(toks) for _ in range(5))+'0'*12
    for o in range(len(s)-12): wins.add(s[o:o+12])
# also all-zero tail windows (end of passed region)
print('windows',len(wins))
res=collections.Counter(); ex={}; bad=collections.Counter()
tails=[[a,b] for a in range(0,5) for b in range(0,5)]+[[a] for a in range(5)]
for kind in ('PC','Aw','Yg','Dp','Xw'):
  for w in wins:
    for tl in tails:
      for pre in ([], [1,1]):
        ds=pre+tl; st=(kind,3,ds,w)
        try: step(st); continue
        except Gap as g: gk=str(g)[:12]
        except Exception: continue
        try: nx=full.tm_to_C(cfg(*st),maxs=20000)
        except full.Halt: res[(kind,'HALT')]+=1; bad[(kind,w)]+=1; continue
        if nx is None: res[(kind,'noC')]+=1; bad[(kind,w,'noC')]+=1; continue
        dl=len(nx[2])-len(ds); res[(kind,dl)]+=1; ex.setdefault((kind,dl),(ds,w,nx[2]))
for k,v in sorted(res.items(),key=str): print(k,v,ex.get(k))
print('bad windows',len(bad)); 
for k,v in list(bad.items())[:15]: print(k,v)
