# which transitions get truncated, and do they close if the continuation is made longer?
import itertools,collections,pickle,sys
import frontclose as fc
from macro import step,Gap,cfg
import full
fc.K=4
W=fc.W; X=fc.X
seen=sorted(pickle.load(open('extra_seeds_fixed.pkl','rb')))
C=collections.Counter(); ex=[]
for f in seen:
    fs=fc.unruns(f)
    for cont in fc.CONT[:14]:
        T=fs+cont
        for r0,tl in fc.TAILS:
            st=('C',r0,list(tl),T); n0=len(T); seq=[]
            for it in range(200):
                if n0-len(st[3])+14>n0:
                    C[(f[:2],st[0])]+=1
                    if len(ex)<12: ex.append((f,cont[:20],r0,tl,seq[-6:]))
                    break
                if st[0]=='C' and st[3].startswith(X) and all(d%2 for d in st[2]) and st[1]%6==0: break
                try: nx=step(st)
                except Gap: nx=full.tm_to_C(cfg(*st),maxs=20000)
                if nx is None: break
                seq.append((nx[0],nx[1],len(nx[3])))
                if nx[0]=='C' and it>0: break
                st=nx
for k,v in C.most_common(15): print(k,v)
for e in ex: print(e)
