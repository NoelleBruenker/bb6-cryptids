import sys, collections
from full import *
tab=collections.Counter()
starts=[('P',r,[1]*m+x,'') for r in (3,6,12,18,24,30) for m in range(1,16) for x in ([],[3],[1,3],[5],[0,1],[2],[1,1,3])]
for st in starts:
    try:
        for it in range(4000):
            if st[0]=='C' and st[2] and all(d%2 for d in st[2]):
                T=st[3].rstrip('0')
                tab[('wrap', 'r%6='+str(st[1]%6), 'T=0010' if T in ('001','0010') else ('blank' if not T else 'more:'+T[:10]))]+=1
            st=fstep(st)
    except Exception: pass
for k,v in sorted(tab.items(), key=lambda x:-x[1])[:20]: print(v,k)
