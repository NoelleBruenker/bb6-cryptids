import collections,re
from full import *
tab=collections.Counter(); ex={}
def comp(s): return re.sub(r'(?:10){2,}',lambda m:'(10)%d'%(len(m.group(0))//2),s)
starts=[('P',r,[1]*m+x,'') for r in (6,12,18,24) for m in range(1,15) for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[7],[0],[2],[1,0,1])]
for st in starts:
    try:
        for it in range(3000):
            T=st[3].rstrip('0')
            idx=[m.start() for m in re.finditer('(?=000)',T)]
            key=(st[0],len(idx), comp(T[:idx[0]+4]) if idx else '')
            tab[key]+=1
            st=fstep(st)
    except Exception as e: pass
for k,v in sorted(tab.items(),key=lambda x:(x[0][0],-x[1]))[:80]: print(k,v)
