import collections
from full import *
def lastnon1(ds):
    for d in reversed(ds):
        if d!=1: return d
    return None
tab=collections.Counter(); ex={}
starts=[('P',r,[1]*m+x,'') for r in (6,12,18) for m in range(1,13) for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[7])]
for st in starts:
    try:
        hist=[]
        for it in range(2500):
            nx=fstep(st)
            if nx[0]=='Yg':
                key=(st[0], lastnon1(nx[2]), nx[2][-1]==0)
                tab[key]+=1
                if lastnon1(nx[2])!=0: ex.setdefault(key,(st[0],st[1],st[2][-6:],st[3][:30],nx[2][-6:]))
            st=nx
    except Exception as e: pass
for k,v in sorted(tab.items(),key=lambda x:-x[1]): print(v,k)
for k,v in ex.items(): print(k,v)
