import sys,random
from msim2 import rule
def g_of(s,cap=400):
    ph,r,D,e,F=s; s=(ph,r,D,e,tuple(F)+(2,)*cap+(1,)); eaten=0
    for k in range(10*cap):
        p=rule(s)
        if p is None: return None
        if p[0] in('N','C9'): return eaten
        if p[0]=='X': eaten+=1
        s=p[1]
    return 'cap'
random.seed(int(sys.argv[1])); bad=0; tot=0
for it in range(int(sys.argv[2])):
    r=random.choice([6,12,18,24]); n=random.randint(1,12)
    D=tuple(random.choice([0,1,1,1,2,3]) for _ in range(n))
    e=('X',random.choice([0,3])); L=random.randint(0,8)
    base=[2]*L
    pos=random.randint(0,L) if L else 0
    w=random.choice([5,8])
    alt=base[:pos]+[w]+base[pos:]  # insert an extra 3k+2 word with k>=1 (an "append")
    g0=g_of(('X',r,D,e,tuple(base))); g1=g_of(('X',r,D,e,tuple(alt)))
    if not isinstance(g0,int) or not isinstance(g1,int): continue
    tot+=1; print(tot,g0,g1,flush=True) if tot%20==0 else None
    # alt has one extra word before infinite 2s; compare overflow word count minus 1
    if g1 < g0:
        bad+=1
        if bad<10: print('DROP',r,D,e,base,'ins',w,'at',pos,g0,g1)
print('tot',tot,'bad',bad)
