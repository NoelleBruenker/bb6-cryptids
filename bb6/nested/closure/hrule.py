# New macro rule candidates for the long Aw gap at half-words:
#  (H)  Aw(ds, H_{3m+1}·R) = Aw(ds+[1]+[0]*(2m-1), R)        m >= 1
#  (H1) Aw(ds, H_1·W_{3k+2}·R) = Aw(ds+[2]+[0]*(2k), R)
# Compared with the raw-TM gap result (both run to the next C).
import random,collections
import full
from macro import cfg
from full import fstep
W=lambda n:'00'+'10'*n
def toC(st):
    for i in range(10000):
        st=fstep(st)
        if st[0]=='C': return st
def norm(c): return (c[0],c[1],c[2],c[3].rstrip('0'))
random.seed(7); R=collections.Counter(); ex=[]
for trial in range(6000):
    m=random.randint(0,6); h=3*m+1
    ws=[random.randint(1,12) for _ in range(random.randint(1,5))]
    rest=''.join(W(n) for n in ws)+W(1)
    ds=[random.randint(0,6) for _ in range(random.randint(1,6))]
    g=full.tm_to_C(cfg('Aw',3*random.randint(1,6),list(ds),'0'+'10'*h+rest),maxs=10**6)
    r=g and None
    if m>=1: key='H'; alt=None
    else:
        if ws[0]%3!=2: R['h1_other']+=1; continue
        key='H1W2'
    R0=cfg('Aw',3,ds,'')  # unused
    # recompute with same r
    pass
print('see hrule2')
