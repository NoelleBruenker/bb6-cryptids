import itertools,sys
from bounce import cstep
LMAX=3
APPS={'none':[()],'0':[(),(0,)],'1':[(),(1,)],'00':[(),(0,0)],'01':[(),(0,),(1,)]}
for nm,APP in APPS.items():
    fr={tuple([0]*(2*j+1)) for j in range(2)}; d=0
    while fr and d<300:
        nx=set()
        for s in fr:
            c=cstep(list(s))
            if c is None: continue
            for a in APP:
                n=tuple(c+list(a))
                if len(n)<=LMAX: nx.add(n)
        fr=nx; d+=1
    ex=sorted(fr,key=lambda s:max(s) if s else 0)[:3]
    print(nm,'survives to',d,'frontier',len(fr),ex)
