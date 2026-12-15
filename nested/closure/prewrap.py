import sys, collections
from full import *
from parity import front
def prewrap(ds):
    ev=[i for i,d in enumerate(ds) if d%2==0]
    if len(ev)!=1: return False
    i=ev[0]
    return ds[i]==0 and i>=1 and all(d==1 for d in ds[i+1:])
tab=collections.Counter(); ex=[]
starts=[('P',r,[1]*m+x,'') for r in (3,6,12,18,24) for m in range(1,14) for x in ([],[3],[1,3],[5],[0,1],[2])]
for st in starts:
    try:
        for it in range(3000):
            if st[0]=='C':
                pw=prewrap(st[2]); T=st[3]; nxt=T[4:10] if front(T)=='F' else ''
                tab[(front(T),pw, 'Fsize1' if T.startswith('0010') and not T.startswith('001010') else '', nxt[:6] if pw else '')]+=1
                if pw and front(st[3])=='F' and len(st[3])>4 and len(ex)<8: ex.append((st[1],st[2][-8:],st[3][:16]))
            st=fstep(st)
    except Exception: pass
print(sorted(tab.items())); 
for e in ex: print(e)
