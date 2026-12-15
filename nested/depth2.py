import sys,random
from collections import Counter,defaultdict
from msim2 import rule
def parks(F): return sum(1 for t in F if not (isinstance(t,int) and t%3==2))
random.seed(int(sys.argv[1])); M=defaultdict(Counter); C=Counter()
mix=eval(sys.argv[4])
for it in range(int(sys.argv[2])):
    r=random.choice([6,12,18,24,30]); n=random.randint(2,int(sys.argv[3]))
    s=('Dp',r,tuple([random.choice(mix) for _ in range(n)]),('D',),())
    for k in range(10**6):
        p=rule(s)
        if p is None: C['NONE']+=1; break
        ph,r_,D,e,F=s
        if p[0] in('N','C9') and ph!='Dp':
            d=parks(F)
            C[p[0],'depth',d]+=1
            if p[0]=='N': M[(d,r_)][len(D)]+=1
        s=p[1]
        if s[0] in('Dp','Q') and not s[4] and s[3] in (('D',),('Q',)) and k>0: break
print(dict(C))
for k in sorted(M): print(k, 'max lenD',max(M[k]),'min',min(M[k]),'n',sum(M[k].values()))
