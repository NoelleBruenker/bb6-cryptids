import random,collections,sys
from pp import run
random.seed(int(sys.argv[1])); stat=collections.Counter(); ex={}
def ksof(D): return [(d-1)//2 for d in D]
for it in range(int(sys.argv[2])):
    m=random.choice([1,3,5,7,9])
    L=random.randint(1,int(sys.argv[3])); p=random.choice([0,0.02,0.05,0.1,0.3,0.6])
    ks=[random.choice([1,1,2,3]) if random.random()<p else 0 for _ in range(L)]
    R=run(m,ks)
    if R['ph']=='end': continue
    c=R['c']
    for cut in (c,c+1):
        R2=run(m,ks[:cut])
        if R2['ph']=='end' or R2['c']<cut-1: continue
        if not (R2['r']%6==0 and all(d%2 for d in R2['D'])): continue
        cks=ksof(R2['D']); j=(R2['r']-6)//6
        if len(cks)==0: stat['child0']+=1; continue
        C=run(2*j+1,cks[1:])
        f=len(cks)-1
        if C['ph']=='end': key=('child-end',)
        else:
            d=C['c']-f
            nest=C['r']%6==0 and all(x%2 for x in C['D'])
            key=('child-ovf','nest' if nest else 'oth','g-f',max(-3,min(d,3)))
        stat[key]+=1; ex.setdefault(key,(m,cut,R2['r'],f,C['c'] if C['ph']!='end' else None))
for k,v in sorted(stat.items(),key=str): print(k,v,ex.get(k,''))
