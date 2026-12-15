import itertools,pickle
import frontclose as fc
from macro import step,Gap,cfg
import full
X=fc.X
seen=pickle.load(open('extra_seeds_fixed.pkl','rb'))
out=0
for f in sorted(seen):
  for ws in itertools.product(range(1,14),repeat=3):
    T=fc.unruns(f)+''.join(fc.W(n) for n in ws)+fc.W(1)
    for r0,tl in fc.TAILS:
        st=('C',r0,list(tl),T); tr=[]
        for it in range(2000):
            if st[0]=='C' and st[3].startswith(X) and all(d%2 for d in st[2]) and st[1]%6==0: break
            try: nx=step(st)
            except Gap: nx=full.tm_to_C(cfg(*st),maxs=20000); tr.append('gap')
            tr.append((nx[0],nx[3][:30]))
            if nx[0]=='C' and it>0:
                fr=fc.front_of(nx[3])
                if fr not in seen and all(k<=16 for t,k in fr):
                    print(f,ws,r0,tl,'\n  ',T[:50],'\n  ',repr(nx[3][:60]),fr,tr[-4:]); out+=1
                break
            st=nx
        if out>4: raise SystemExit
