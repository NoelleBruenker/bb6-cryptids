import sys, collections
from full import *
stats=collections.Counter(); ex=[]
starts=[('P',r,[1]*m+x,'') for r in (3,6,12,18,24) for m in range(1,14) for x in ([],[3],[1,3],[5],[0,1],[2])]
for st in starts:
    try:
        for it in range(3000):
            if st[0]=='C' and st[3].startswith('0010110'):
                ao=all(d%2 for d in st[2]) and len(st[2])>0
                stats[('X-front', 'allodd' if ao else 'has-even', st[1]%6)]+=1
                if ao and len(ex)<5: ex.append((st[1],st[2][-8:],len(st[2])))
            st=fstep(st)
    except Exception as e: stats['EXC']+=1
print(stats); print(ex)
