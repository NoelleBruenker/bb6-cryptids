import sys,random
from oracle import oracle
from msim import rule
def canon(S):
    if isinstance(S,str): return S
    ph,r,D,pre,F=S; return (ph,r,tuple(D),(pre+''.join('00'+'10'*m for m in F)).rstrip('0'))
random.seed(int(sys.argv[1])); ok=bad=none=0
for it in range(int(sys.argv[2])):
    r=random.choice([3,3,6,9,12]); D=[random.choice([0,0,1,1,2,3,4]) for _ in range(random.randint(0,5))]
    A=('Y',r,tuple(D),'0',(1,))
    p=rule(A)
    if p is None: none+=1; continue
    p=rule(p[1])
    if p is None: none+=1; continue
    a,b,_=oracle(r,D,'Y','0',[1],maxn=200000)
    B=(b[0],b[1],b[2],b[4],b[5])
    if canon(p[1])==canon(B): ok+=1
    else: bad+=1; print('bad',A,p,B)
print(ok,bad,none)
