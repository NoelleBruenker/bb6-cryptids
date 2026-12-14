import sys,random,re
from collections import Counter
from msim import rule, alt
def phi(D):
    for d in reversed(D):
        if d!=1: return 1 if d==0 else 0
    return 0
def wc(m): return '1' if m==1 else ('a' if m%3==1 else ('b' if m%3==2 else 'c'))
def shape(s):
    ph,r,D,pre,F=s
    if not F and pre.endswith('1'): pre+='0'
    if ph=='X': pc='X%d'%(alt(pre,'10')%3)
    elif ph=='Y': pc='Y'+('E' if pre=='' else ('0' if pre=='0' else 'j'))
    elif ph=='Dp': pc='Dp'+('' if pre=='' else 'H%s'%wc(alt(pre,'0')+1))
    else: pc='Q'
    fs=''.join(wc(m) for m in F)
    fs=re.sub('b+','B',fs)
    return (pc,'phi%d'%phi(D),'r3' if r==3 else 'r>3', fs)
random.seed(int(sys.argv[1])); C=Counter()
for it in range(int(sys.argv[2])):
    r=random.choice([6,12,18,24,30,36,9,15,21]); n=random.randint(1,30)
    s=('Dp',r,tuple([random.choice([1,1,1,3,5,7,9,11]) for _ in range(n)]),'',())
    k=0
    while True:
        C[shape(s)]+=1
        p=rule(s)
        if p is None: print('NONE',s); break
        s=p[1]; k+=1
        if s[0] in('Dp','Q') and not s[4] and s[3]=='' : break
for k,v in sorted(C.items(),key=lambda x:-x[1]): print(v,k)
