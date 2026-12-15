import sys, collections, random
from full import *
stats=collections.Counter()
random.seed(3)
starts=[('P',r,[1]*m+x,'') for r in (6,12,18,24,30) for m in range(1,14) for x in ([],[3],[1,3],[5])]
for st in starts:
    try:
        for it in range(4000):
            nx=fstep(st)
            if st[0]=='C' and nx[0]=='Yg':
                front='X' if st[3].startswith('0010110') else ('F' if st[3].startswith('0010') and not st[3].startswith('001010') else st[3][:6])
                stats[(front, 'single' if len(st[2])==1 else ('none' if not st[2] else 'multi'), st[1]%6)]+=1
            st=nx
    except Exception as e: stats['EXC '+str(e)[:20]]+=1
for k,v in sorted(stats.items(), key=lambda x:-x[1]): print(v,k)
