import random,collections,sys,pickle
from pp import run
random.seed(2); cases=[]
def ksof(D): return [(d-1)//2 for d in D]
for it in range(6000):
    m=random.choice([1,3,5,7,9])
    L=random.randint(1,400); p=random.choice([0,0.02,0.05,0.1,0.3,0.6])
    ks=[random.choice([1,1,2,3]) if random.random()<p else 0 for _ in range(L)]
    R=run(m,ks)
    if R['ph']=='end': continue
    c=R['c']
    for cut in (c,c+1):
        R2=run(m,ks[:cut])
        if R2['ph']=='end' or R2['c']<cut-1: continue
        if not (R2['r']%6==0 and all(d%2 for d in R2['D'])): continue
        cks=ksof(R2['D']); j=(R2['r']-6)//6
        if not cks: continue
        C=run(2*j+1,cks[1:])
        if C['ph']!='end' and C['c']==len(cks)-1 and C['r']%6==0 and all(x%2 for x in C['D']):
            cases.append((m,ks[:cut]))
print(len(cases)); 
for m,f in cases[:18]: print(m,len(f),[i for i,k in enumerate(f) if k][:10],[k for k in f if k][:10])
pickle.dump(cases,open('dbl4.pkl','wb'))
