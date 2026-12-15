import collections
from full import *
from phi import phi
from macro import odds_split
tab=collections.Counter(); ex={}
starts=[('P',r,[1]*m+x,'') for r in (6,12,18,24) for m in range(1,15) for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[7],[0],[2],[1,0,1])]
for st in starts:
    try:
        for it in range(3000):
            nx=fstep(st)
            if st[0]=='C':
                pre,ks=odds_split(st[2])
                if pre and nx[0]=='PC': tab[('L5',phi(nx[2])==phi(st[2])-1)]+=1
            if st[0] in ('C','PC','Aw','Dp','Yg','Xw'):
                T=st[3].rstrip('0')
                for pat in ('0010110','0001'):
                    i=T.find(pat,1)
                    key=(st[0],pat,i>=0)
                    tab[key]+=1
                    if i>=0: ex.setdefault(key,(T[:40],i))
            st=nx
    except Exception as e: pass
for k,v in sorted(tab.items()): print(k,v,ex.get(k,''))
