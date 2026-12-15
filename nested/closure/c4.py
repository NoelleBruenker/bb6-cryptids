import collections
from full import *
from phi import phi
tab=collections.Counter(); ex={}
starts=[('P',r,[1]*m+x,'') for r in (6,12,18,24) for m in range(1,15) for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[7],[0],[2],[1,0,1])]
for st in starts:
    try:
        prev=None
        for it in range(3000):
            if st[0] in('C','Aw') and st[3].startswith('0010001'):
                key=(st[0], prev[0] if prev else None, phi(st[2])%2)
                tab[key]+=1; ex.setdefault(key,(prev[:3] if prev else None, prev[3][:20] if prev else None, st[2][-5:]))
            prev=st; st=fstep(st)
    except Exception as e: pass
for k,v in sorted(tab.items(),key=lambda x:-x[1]): print(v,k,ex[k])
