import sys, collections
from full import *
from parity import front
from phi import phi
tab=collections.Counter(); ex=[]
starts=[('P',r,[1]*m+x,'') for r in (6,12,18) for m in range(1,11) for x in ([],[3],[1,3],[0,1])]
for st in starts:
    try:
        for it in range(1500):
            if st[0]=='C' and len(st[3].rstrip('0'))>4:
                f=front(st[3]); p=phi(st[2])%2
                tab[(f=='X', p)]+=1
                if (f=='X')!=(p==1) and len(ex)<6: ex.append((f,st[1],st[2][-8:],st[3][:14]))
            st=fstep(st)
    except Exception as e: pass
print(sorted(tab.items())); [print(e) for e in ex]
