import sys,random
from collections import Counter
from msim2 import rule
def phi(D):
    for d in reversed(D):
        if d!=1: return 1 if d==0 else 0
    return 0
def isw(t): return isinstance(t,int)
random.seed(int(sys.argv[1])); C=Counter(); EX=[]
for it in range(int(sys.argv[2])):
    r=random.choice([6,12,18,24,9,15,21]); nd=random.randint(1,4)
    D=tuple(random.choice([1,1,3,5,7]) for _ in range(nd))
    j=random.choice([0,0,3,6]); n=random.randint(0,60)
    F=tuple(random.choice([2,2,2,5,8]) for _ in range(n))+(1,)
    s=('X',r,D,('X',j),F); start=s
    for k in range(300000):
        p=rule(s)
        if p is None: C['NONE',s[0],s[3][0]]+=1; EX.append(('NONE',start,k,s[:4],s[4][:5])); break
        ph,r_,D_,e,F_=s
        if p[0] in('N','C9') and ph!='Dp':
            fl=0
            for t in F_:
                if isw(t) and t%3==2: fl+=1
                else: break
            if fl==0 and F_:
                C['link1',p[0],'len(D)=%d'%min(len(D_),2),'F0=%s'%(F_[0],)]+=1
                if len(EX)<40: EX.append(('L1',start,k,(ph,r_,D_,e,F_[:4])))
        if ph=='Y' and phi(D_)==0: C['inverted']+=1
        s=p[1]
        if s[0] in('Dp','Q') and not s[4] and s[3] in (('D',),('Q',)): C['OUT']+=1; break
    else: C['LONG']+=1
for k,v in sorted(C.items(),key=lambda x:-x[1]): print(v,k)
for x in EX[:25]: print(str(x)[:260])
