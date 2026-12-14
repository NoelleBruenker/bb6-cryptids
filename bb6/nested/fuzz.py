import sys,random
from collections import Counter
from oracle import oracle
from msim import rule
def canon(S):
    if isinstance(S,str): return S
    ph,r,D,pre,F=S; return (ph,r,tuple(D),(pre+''.join('00'+'10'*m for m in F)).rstrip('0'))
random.seed(int(sys.argv[1])); C=Counter(); EX={}
def rw(): return random.choice([1,1,2,2,2,4,5,5,7,8,10,11,3,6])
for it in range(int(sys.argv[2])):
    ph=random.choice(['X','Y','Dp','Dp','Q'])
    r=random.choice([3,3,3,6,9,12,15])
    D=[random.choice([0,1,1,1,2,3,4,5]) for _ in range(random.randint(0,6))]
    F=[rw() for _ in range(random.randint(0,4))]
    if F and random.random()<0.8: F[-1]=1
    n=random.randint(0,7)
    if ph=='X': pre='10'+'10'*n
    elif ph=='Y': pre=random.choice(['','0','010'+'10'*n])
    elif ph=='Dp': pre=random.choice(['','0'+'10'*(n+1)])
    else: pre=''
    if ph=='Y' and pre=='' : F=[]
    A=(ph,r,tuple(D),pre,tuple(F))
    p=rule(A)
    if p is None: C['none',ph,pre[:3]]+=1; EX.setdefault(('none',ph,pre[:3]),A); continue
    a,b,nn=oracle(r,D,ph,pre,F,maxn=200000)
    if isinstance(b,str): C['oracle-'+b]+=1; EX.setdefault('oracle-'+b,A); continue
    B=(b[0],b[1],b[2],b[4],b[5])
    if canon(p[1])==canon(B): C['ok']+=1
    else: C['bad',p[0]]+=1; EX.setdefault(('bad',p[0]),(A,p[1],B))
for k,v in sorted(C.items(),key=lambda x:-x[1]): print(v,k,'  ',str(EX.get(k,''))[:300])
