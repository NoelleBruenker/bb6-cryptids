import random,sys
from msim import cstep
def run(m,ks,maxc=10**6):
    """process P: Y step, X step, append 0^(2k_i); stop at bigend. returns dict"""
    r,D=3,[0]*m; T=0; Z=0; c=0
    it=iter(ks)
    while True:
        for ph in 'YX':
            x=cstep(r,D)
            if x is None: return dict(ph=ph,r=r,D=tuple(D),T=T,Z=Z,c=c)
            r,D=x; D=list(D); T+=1
        k=next(it,None)
        if k is None: return dict(ph='end',r=r,D=tuple(D),T=T,Z=Z,c=c)
        D+= [0]*(2*k); Z+=2*k; c+=1
if __name__=='__main__':
    random.seed(int(sys.argv[1]))
    for it in range(int(sys.argv[2])):
        m=random.choice([1,3,5]); p=random.choice([0,.05,.1,.3])
        ks=[random.choice([1,1,2]) if random.random()<p else 0 for _ in range(3000)]
        R=run(m,ks)
        if R['ph']=='end': continue
        D=R['D']
        print(m,p,R['ph'],'r',R['r'],'|D|',len(D),'T',R['T'],'c',R['c'],'Z',R['Z'],'nonone',sum(d!=1 for d in D),'max',max(D) if D else 0)
