import collections,re
from full import *
tab=collections.Counter()
def tail(s):
    m=re.search(r'(0?0?)((?:10)*)$',s)
    return (m.group(1), len(m.group(2))//2)
starts=[('P',r,[1]*m+x,'') for r in (6,12,18,24) for m in range(1,10) for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[7],[0],[2],[1,0,1])]
for st in starts:
    try:
        for it in range(1200):
            T=st[3].rstrip('0')
            segs=re.split('000+',T)
            for i,s in enumerate(segs[:-1]):
                a,n=tail(s)
                tab[(st[0], i==0, a, min(n,9), s=='0010')]+=1
            st=fstep(st)
    except Exception as e: pass
for k,v in sorted(tab.items()): print(k,v)
