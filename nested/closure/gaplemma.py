import itertools,collections
import full
from macro import step, Gap, cfg
def no11(n):
    out=['']
    for _ in range(n): out=[s+c for s in out for c in '01' if not (c=='1' and s.endswith('1'))]
    return out
X='0010110'
wins=[w for w in no11(14)]
xw=[X+w for w in no11(9) if not w.startswith('1')]
tails=[(3,[1,1,0,0]),(3,[2]),(3,[0,1]),(6,[0,1]),(12,[0,1,1]),(9,[3,1]),(6,[]),(3,[1,0,1,1]),(18,[1,1]),(3,[0])]
R=collections.Counter(); ex={}
def s1(T):
    T=T.rstrip('0'); b=T[7:] if T.startswith(X) else T
    return '11' not in b
for kind in ('C','PC','Aw','Dp','Yg','Xw'):
    W = wins + (xw if kind in ('C','PC') else [])
    for w in W:
        for r,ds in tails:
            st=(kind,r,list(ds),w+'0010'+'0010')
            try: step(st); continue
            except Gap: pass
            except Exception: continue
            try: nx=full.tm_to_C(cfg(*st),maxs=20000)
            except full.Halt: R[(kind,'HALT')]+=1; ex.setdefault((kind,'HALT'),(r,ds,w)); continue
            if nx is None: R[(kind,'noC')]+=1; ex.setdefault((kind,'noC'),(r,ds,w)); continue
            app = nx[2][:len(ds)]==ds
            k=(kind, 'append' if app else 'MOD', 'S1' if s1(nx[3]) else 'NOT_S1')
            R[k]+=1; ex.setdefault(k,(r,ds,w,nx[2][-5:],nx[3][:16]))
for k,v in sorted(R.items(),key=str): print(k,v,ex.get(k))
