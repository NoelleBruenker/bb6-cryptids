import collections
from full import *
from parity import front
from phi import phi
tab=collections.Counter(); ex={}
starts=[('P',r,[1]*m+x,'') for r in (6,12,18) for m in range(1,13) for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[7])]
for st in starts:
    try:
        prevC=None
        for it in range(2500):
            if st[0]=='C':
                if prevC is not None and front(st[3])[:1]=='X':
                    a=prevC[2]; b=st[2]; i=0
                    while i<min(len(a),len(b)) and a[i]==b[i]: i+=1
                    key=(tuple(a[i:])[:6],tuple(b[i:])[:8],len(a)-i,len(b)-i, phi(a)%2, phi(b)%2, front(prevC[3])[:2])
                    tab[key]+=1
                prevC=st
            st=fstep(st)
    except Exception as e: pass
for k,v in sorted(tab.items(),key=lambda x:-x[1])[:40]: print(v,k)
