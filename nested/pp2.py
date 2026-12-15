import random,sys
from pp import run
def nest_check(R):
    r1=R['r']; D1=R['D']
    if r1%6: return None
    J=(r1-6)//6
    ks=[(d-1)//2 for d in D1]
    R2=run(2*J+1,ks+[0]*0)
    return R2
if __name__=='__main__':
    random.seed(int(sys.argv[1])); worst=None
    for it in range(int(sys.argv[2])):
        m=random.choice([1,3,5,7]); p=random.choice([.005,.01,.02,.05])
        ks=[random.choice([1,1,1,2,3]) if random.random()<p else 0 for _ in range(int(sys.argv[3]))]
        R=run(m,ks)
        if R['ph']=='end' or R['r']%6: continue
        R2=nest_check(R)
        f=len(R['D']); ok = R2['ph']=='end'
        print(m,p,'r1',R['r'],'|D1|',f,'D1',''.join(map(str,R['D']))[:40],'Z1',R['Z'],'depth2:',R2['ph'],'c2',R2['c'],'r2',R2['r'],'OK' if ok else 'FAIL',flush=True)
