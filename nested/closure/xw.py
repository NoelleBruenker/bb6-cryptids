import collections
from full import *
from phi import phi
from parity import front
tab=collections.Counter()
starts=[('P',r,[1]*m+x,'') for r in (6,12,18,24) for m in range(1,15) for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[7],[0],[2],[1,0,1])]
for st in starts:
    try:
        h=[]
        for it in range(3000):
            if st[0]=='Xw':
                # find previous C
                i=len(h)-1
                while h[i][0]!='C': i-=1
                path='>'.join(x[0] for x in h[i:])
                tab[(path, front(h[i][3])[:2], phi(h[i][2])%2, phi(st[2])%2)]+=1
            h.append(st); h=h[-30:]; st=fstep(st)
    except Exception as e: pass
for k,v in sorted(tab.items(),key=lambda x:-x[1]): print(v,k)
