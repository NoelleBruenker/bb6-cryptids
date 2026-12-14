import sys,random
from collections import Counter
from msim import rule
random.seed(int(sys.argv[1])); C=Counter()
for it in range(int(sys.argv[2])):
    r=random.choice([6,12,18,24,30,36,9,15,21]); n=random.randint(1,30)
    s=('Dp',r,tuple([random.choice([1,1,1,3,5,7,9,11]) for _ in range(n)]),'',())
    k=0
    while True:
        p=rule(s)
        ph,r,D,pre,F=s
        if p[0] in('N','C9') and ph=='X': C['Xbig','F0=1' if F and F[0]==1 else 'F0>1', 'len(D)=%d'%min(len(D),3)]+=1
        if any(F[i]==1 and F[i+1]==1 for i in range(len(F)-1)): C['adjacent 1 1 in F',ph]+=1
        s=p[1]; k+=1
        if s[0] in('Dp','Q') and not s[4] and s[3]=='': break
for k,v in sorted(C.items()): print(v,k)
