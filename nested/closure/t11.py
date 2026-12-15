import collections
from full import *
tab=collections.Counter(); ex={}
starts=[('P',r,[1]*m+x,'') for r in (6,12,18,24) for m in range(1,15) for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[7],[0],[2],[1,0,1])]
for st in starts:
    try:
        for it in range(3000):
            T=st[3].rstrip('0'); s=0
            if st[0] in('C','PC') and T.startswith('0010110'): s=7
            i=T.find('11',s if s else 0)
            key=(st[0],s>0,i>=0, T[:3] if st[0]=='C' else '')
            tab[key]+=1
            if i>=0: ex.setdefault(key,(T[:30],i))
            st=fstep(st)
    except Exception as e: pass
for k,v in sorted(tab.items()): print(k,v,ex.get(k,''))
