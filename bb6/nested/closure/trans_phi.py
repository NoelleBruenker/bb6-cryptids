import sys, collections
from full import *
import full
from parity import front
from phi import phi
tab=collections.Counter(); ex={}
starts=[('P',r,[1]*m+x,'') for r in (6,12,18) for m in range(1,11) for x in ([],[3],[1,3],[0,1],[5])]
for st in starts:
    try:
        prevC=None; path=[]
        for it in range(1500):
            if st[0]=='C':
                if prevC is not None and len(prevC[3].rstrip('0'))>4:
                    f1=front(prevC[3]); f2=front(st[3])
                    key=(f1, phi(prevC[2])%2, '>'.join(path), f2, phi(st[2])%2)
                    tab[key]+=1; ex.setdefault(key,(prevC[1],prevC[2][-6:],prevC[3][:12],st[1],st[2][-6:]))
                prevC=st; path=[]
            nx=fstep(st)
            if st[0]!='C': path.append(st[0])
            st=nx
    except Exception as e: pass
for k,v in sorted(tab.items(), key=lambda x:-x[1]): print(v,k,ex[k])
