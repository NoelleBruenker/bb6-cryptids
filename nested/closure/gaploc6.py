# remaining gaps after adding the (H)/(H1) rules: max steps / right excursion beyond the first token, over the exact closure (3 words, sizes <= 8)
import gaploc, full, collections, re, sys, itertools
import frontclose as fc; fc.K=4
import macro2
from macro import Gap,cfg
import fcexact
X=fc.X; orig=gaploc.tm_to_C
M=collections.defaultdict(lambda:[0,0,0]); ex={}
CONTS=[''.join(fc.W(n) for n in ws)+fc.W(1) for k in range(4) for ws in itertools.product(range(1,9),repeat=k)]
for f in sorted(fcexact.seen):
    fs=fc.unruns(f)
    for cont in CONTS:
        T=fs+cont
        for r0,tl in fc.TAILS[:8]:
            st=('C',r0,list(tl),T)
            for it in range(2000):
                if st[0]=='C' and st[3].startswith(X) and all(d%2 for d in st[2]) and st[1]%6==0: break
                try: nx=macro2.step(st)
                except Gap:
                    gaploc.STAT.clear(); nx=orig(cfg(*st)); v=list(gaploc.STAT.values())[0]
                    key=(st[0],st[3][:3])
                    m=M[key]
                    if v[0]>m[0]: m[0]=v[0]; ex[key]=(st[3][:30],v)
                    m[1]=max(m[1],v[2]); m[2]+=1
                if nx[0]=='C' and it>0: break
                st=nx
for k,v in sorted(M.items()): print(k,'maxsteps',v[0],'maxright',v[1],'count',v[2],ex[k])
