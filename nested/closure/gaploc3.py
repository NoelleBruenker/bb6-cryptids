import gaploc, full, collections
import frontclose as fc; fc.K=4
from macro import step,Gap,cfg
import fcexact,pickle
X=fc.X
H=collections.Counter(); ex={}
orig=gaploc.tm_to_C
for f in sorted(fcexact.seen):
    fs=fc.unruns(f)
    for cont in fc.CONT:
        T=fs+cont
        for r0,tl in fc.TAILS:
            st=('C',r0,list(tl),T)
            for it in range(2000):
                if st[0]=='C' and st[3].startswith(X) and all(d%2 for d in st[2]) and st[1]%6==0: break
                try: nx=step(st)
                except Gap as g:
                    gaploc.STAT.clear(); nx=orig(cfg(*st))
                    v=gaploc.STAT['A'] if 'A' in gaploc.STAT else list(gaploc.STAT.values())[0]
                    key=(st[0],v[0]>19,v[2]>10)
                    H[key]+=1
                    big=(v[0]//10)
                    if big not in ex: ex[big]=(st[0],st[1],st[2][-3:],st[3][:50],'->',nx[0],nx[2][-8:],nx[3][:30],v)
                if nx[0]=='C' and it>0: break
                st=nx
print(H)
for k,v in ex.items(): print(k,v)
