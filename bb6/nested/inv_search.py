import sys,random
from collections import Counter
from msim import rule
def phi(D):
    for d in reversed(D):
        if d!=1: return 1 if d==0 else 0
    return 0
random.seed(int(sys.argv[1])); C=Counter()
for it in range(int(sys.argv[2])):
    r=random.choice([6,12,18,24,30,36,42,9,15,21,27]); n=random.randint(1,int(sys.argv[3]))
    s=('Dp',r,tuple([random.choice([1,1,1,3,5,7,9,11,13]) for _ in range(n)]),'',())
    start=s; inv=False
    for k in range(300000):
        p=rule(s)
        if p is None: C['NONE',s[0]]+=1; print('NONE',start,k,s[0],s[1],s[2][:10],s[3][:10],s[4][:8],flush=True); break
        ph,r_,D,pre,F=s
        if ph=='Y' and phi(D)==0:
            if not inv: C['inverted Y seen']+=1; inv=True
        s=p[1]
        if s[0] in('Dp','Q') and not s[4] and s[3]=='': C['OUT']+=1; break
    else: C['LONG']+=1
print(dict(C))
