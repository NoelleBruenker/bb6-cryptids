import sys,random
from collections import Counter
from msim import rule
random.seed(int(sys.argv[1])); C=Counter()
for it in range(int(sys.argv[2])):
    r=random.choice([6,12,18,24,30]); n=random.randint(1,10)
    s=('Dp',r,tuple([1]+[random.choice([1,1,3,5]) for _ in range(n)]),'',())
    for i in range(int(sys.argv[3])):
        ph,r,D,pre,F=s
        key=(ph, 'pre:'+(pre if len(pre)<4 else pre[:3]+'..%d'%(len(pre)%6)), 'F0:'+('-' if not F else str(F[0]%3)+('one' if F[0]==1 else '')), 'Flast:'+('-' if not F else str(F[-1])))
        p=rule(s)
        if p is None: C['NONE']+=1; break
        C[(p[0],)+key]+=1; s=p[1]
for k,v in sorted(C.items(),key=lambda x:-x[1]): print(v,k)
