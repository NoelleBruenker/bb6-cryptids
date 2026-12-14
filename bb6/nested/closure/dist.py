import sys, collections
from full import *
from parity import front
tab=collections.Counter()
starts=[('P',r,[1]*m+x,'') for r in (6,12,18,24) for m in range(1,14) for x in ([],[3],[1,3],[0,1],[2])]
for st in starts:
    seq=[]
    try:
        for it in range(3000):
            if st[0]=='C': seq.append((front(st[3]), bool(st[2]) and all(d%2 for d in st[2]), st[3][:12]))
            st=fstep(st)
    except Exception: pass
    # distance to next wrap
    nxt=None
    for i in range(len(seq)-1,-1,-1):
        f,w,T=seq[i]
        if w: nxt=i
        if nxt is not None and nxt>i:
            tab[(f, (nxt-i)%2)]+=1
print(sorted(tab.items()))
