import sys,random
from collections import Counter
from msim2 import rule
def isw(t): return isinstance(t,int)
random.seed(int(sys.argv[1])); C=Counter(); EX=[]
for it in range(int(sys.argv[2])):
    r=random.choice([6,12,18,24,30,36,42,9,15,21,27,33]); n=random.randint(1,int(sys.argv[3]))
    s=('Dp',r,tuple([random.choice([1,1,1,3,5,7,9,11,13]) for _ in range(n)]),('D',),())
    start=s; depth=0
    for k in range(400000):
        p=rule(s)
        if p is None: C['NONE']+=1; EX.append(('NONE',start,s)); break
        ph,r_,D,e,F=s
        if p[0] in('N','C9') and ph!='Dp' or (p[0] in ('N','C9') and e!=('D',)):
            head=F[0] if F else None
            frame_left=0
            for t in F:
                if isw(t) and t%3==2: frame_left+=1
                else: break
            C['big',ph,e[0],p[0],'frameleft=%s'%('0' if frame_left==0 else '>0'),'len(D)=%d'%min(len(D),2)]+=1
            if frame_left==0 and F:
                EX.append((p[0],start,k,(ph,r_,D,e,F[:6])))
        s=p[1]
        if s[0] in('Dp','Q') and not s[4] and s[3] in (('D',),('Q',)) and k>0: C['OUT']+=1; break
for k,v in sorted(C.items(),key=lambda x:-x[1]): print(v,k)
for x in EX[:15]: print(str(x)[:300])
