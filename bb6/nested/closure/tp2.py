import collections
from full import *
from parity import front
from phi import phi
tab=collections.Counter()
starts=[('P',r,[1]*m+x,'') for r in (6,12,18) for m in range(1,13) for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[7])]
for st in starts:
    try:
        prevC=None
        for it in range(2500):
            if st[0]=='C':
                if prevC is not None:
                    f1=front(prevC[3])[:2]; f2=front(st[3])[:2]
                    tab[(f1,phi(prevC[2])%2,f2,phi(st[2])%2)]+=1
                prevC=st
            st=fstep(st)
    except Exception as e: pass
for k,v in sorted(tab.items()): print(k,v)
