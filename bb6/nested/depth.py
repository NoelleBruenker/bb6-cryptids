import sys,random
from collections import Counter
from msim2 import rule
def parks(F):
    # number of park tokens (non-B words) in F
    return sum(1 for t in F if not (isinstance(t,int) and t%3==2))
random.seed(int(sys.argv[1])); C=Counter(); EX=[]
for it in range(int(sys.argv[2])):
    r=random.choice([6,12,18,24,30,36,42]); n=random.randint(2,int(sys.argv[3]))
    s=('Dp',r,tuple([1]*random.randint(0,3)+[random.choice([1,1,1,1,1,3,5]) for _ in range(n)]),('D',),())
    for k in range(10**6):
        p=rule(s)
        if p is None: C['NONE']+=1; break
        ph,r_,D,e,F=s
        if p[0] in('N','C9'):
            d=parks(F)+(1 if ph in ('X',) or e[0]=='H' else 0)
            C[p[0],ph,'depth=%d'%d,'lenD=%d'%min(len(D),9)]+=1
            if d>=2 and len(EX)<10: EX.append((p[0],ph,r_,D[:12],e,F[:8]))
        s=p[1]
        if s[0] in('Dp','Q') and not s[4] and s[3] in (('D',),('Q',)) and k>0: C['OUT']+=1; break
    else: C['LONG']+=1
for k,v in sorted(C.items(),key=str): print(v,k)
for x in EX: print(x)
