# Which (macro kind, local rule) pairs fire, and how the macro state changes.
import random, collections, macro4
from macro import cfg
random.seed(1)
seen=collections.Counter(); ex={}
def rstate():
    kind=random.choice(['C','PC','Aw','Dp','Yg','Xw','P','Q'])
    r=random.choice([3,6,9,12])
    ds=[random.randint(0,4) for _ in range(random.randint(1,4))]
    if kind=='PC' and ds[-1]==0: ds[-1]=1
    T='' if kind in 'PQ' else ''.join(random.choice('01') for _ in range(random.randint(0,12)))
    return (kind,r,ds,T)
for it in range(400000):
    st=rstate()
    L,s,R=cfg(*st); R2=R+'0'*16
    for name,l,sa,r,l2,sb,r2 in macro4.LOC:
        if sa==s and L.endswith(l) and R2.startswith(r):
            c=macro4.local(st)
            if c is None: break
            # describe
            k,rr,ds,T=st; k2,rr2,ds2,T2=c
            i=0
            while i<min(len(ds),len(ds2)) and ds[i]==ds2[i]: i+=1
            key=(name,k,k2,rr2-rr,len(ds)-i,tuple(ds2[i:]) if len(ds2)-i<=3 else 'long')
            # generalise: did only the tail change?
            sig=(name,k,k2,rr2==rr, 'dsTailDrop=%d'%(len(ds)-i), 'add=%s'%(ds2[i:],), 'lastIn=%s'%(ds[i:],))
            seen[(name,k,k2)]+=1; ex.setdefault((name,k,k2),[]).append((st,c))
            break
for key,n in sorted(seen.items()):
    print(key,n)
    for st,c in ex[key][:3]: print('    ',st,'->',c)
