# Over-approximate T-only system: digits abstracted; nests may happen at any C.
import random, re, sys, collections
from macro import step, Gap
def rwm(): return '00'+'101010'*random.randint(0,2)+'1010'
def tstep(kind,T,pn):
    """returns (kind,T) next; uses macro.step with dummy digits for T-only branches"""
    if kind=='C':
        if random.random()<pn:
            full='0'+''.join(rwm() for _ in range(random.randint(0,2)))+T
            if (full+'0000').startswith('0001'): return ('Yg',full[4:])
        return ('PC',T)
    ds=[1,2,1]
    nk,r,nds,nT=step((kind,3,ds,T))
    return (nk,nT)
random.seed(int(sys.argv[1])); gaps=collections.Counter(); n=0
for trial in range(int(sys.argv[2])):
    st=('C','0010')
    for it in range(int(sys.argv[3])):
        if st[0] in ('P','Q'): st=('C','0010'); continue
        try: st=tstep(*st, float(sys.argv[4]))
        except Gap as g:
            gaps[str(g)[:40]]+=1
            break
        n+=1
print(n,gaps.most_common(15))
