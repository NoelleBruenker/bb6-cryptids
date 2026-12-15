import random,sys
from collections import Counter
from ms import macro_run
from msim import rule
def canon(S):
    if isinstance(S,str): return S
    ph,r,D,pre,F=S; return (ph,r,tuple(D),(pre+''.join('00'+'10'*m for m in F)).rstrip('0'))
random.seed(int(sys.argv[1])); U=Counter(); EX={}; tot=0; ok=0; bad=Counter()
for it in range(int(sys.argv[2])):
    r=random.choice([6,12,18,24,30,36]); n=random.randint(1,16)
    ds=[1]+[random.choice([1,1,1,3,5,7,9]) for _ in range(n-1)]
    sts=[s for _,s in macro_run(r,ds,300000) if s!='HALT']
    for a,b in zip(sts,sts[1:]):
        tot+=1
        A=(a[0],a[1],a[2],a[4],a[5]); B=(b[0],b[1],b[2],b[4],b[5])
        p=rule(A)
        if p is None:
            key=('none',a[0],a[4][:4],a[5][:1],a[1]%6 if a[1]>3 else 3, a[2][:1])
            U[key]+=1; EX.setdefault(key,(A,B))
        elif canon(p[1])!=canon(B):
            bad[p[0]]+=1; EX.setdefault(('bad',p[0]),(A,B,p[1]))
        else: ok+=1
print('pairs',tot,'ok',ok,'bad',dict(bad))
for k in bad: print('BAD',k,EX[('bad',k)])
for k,v in U.most_common(40): print(v,k); A,B=EX[k]; print('      A',A[0],A[1],A[2][:14],A[3][:14],A[4][:6]); print('      B',B[0],B[1],B[2][:14],B[3][:14],B[4][:6])
