# For long continuations (two words, total >= 30 cells), list truncated transitions and how many tokens the sweep ate.
import collections,pickle,itertools
import frontclose as fc
from macro import step,Gap,cfg
import full
W=fc.W; X=fc.X
seen=sorted(pickle.load(open('extra_seeds_fixed.pkl','rb')))
C=collections.Counter(); ex=[]
conts=[W(a)+W(b)+W(1) for a in range(1,14) for b in range(1,14) if 4+2*a+2*b>=30]
for f in seen:
    fs=fc.unruns(f)
    for cont in conts:
        T=fs+cont
        for r0,tl in fc.TAILS:
            st=('C',r0,list(tl),T); n0=len(T); seq=[]
            for it in range(400):
                if len(st[3])<14:
                    C[(st[0],f)]+=1
                    if len(ex)<10: ex.append((f,cont,r0,tl,seq[-8:]))
                    break
                if st[0]=='C' and st[3].startswith(X) and all(d%2 for d in st[2]) and st[1]%6==0: break
                try: nx=step(st)
                except Gap: nx=full.tm_to_C(cfg(*st),maxs=20000)
                if nx is None: break
                seq.append((nx[0],nx[1],nx[3][:12]))
                if nx[0]=='C' and it>0: break
                st=nx
print(sum(C.values()))
for k,v in C.most_common(10): print(k,v)
for e in ex: print(e)
