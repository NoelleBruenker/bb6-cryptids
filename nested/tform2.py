import random
def trans(st,x):
    k=x//2
    if st=='E':
        if x==1: return 'E',1,0
        if x==0: return 'Z',1,0
        if x%2==0: return 'W',2**(k-1),0
        return 'Z',2**k,-2**k
    if st=='Z':
        if x%2==0: return 'W',2**k,1
        return 'Z',2**(k+1),-(2**(k+1)-1)
    if x%2==0: return 'Z',2**(k+1),-(2**(k+1)-2)
    return 'W',2**(k+1),2
def fold(S,st='E'):
    a,b=1,0
    for x in reversed(S):
        st,m,c=trans(st,x); a,b=a*m,a*c+b
    return st,a,b
def U(S):
    o=[]
    for d in S: o+=[0]*(d-1)+[1]
    return o
random.seed(1)
rows=set()
for it in range(3000):
    tau=[random.choice([1,1,3,5,7]) for _ in range(random.randint(0,5))]
    s,a,b=fold(tau); s2,a2,b2=fold(U(tau))
    rows.add((s,s2, a2==a, a2/a if a else None, b2-b, (b2-b)==(a2-a) , b2+a2==b+a ))
for r in sorted(rows,key=str)[:30]: print(r)
ok=True
for it in range(5000):
    tau=[random.choice([1,1,3,5,7,9]) for _ in range(random.randint(0,6))]
    s,a,b=fold(tau); s2,a2,b2=fold(U(tau))
    if s=='Z' and not (s2=='W' and 2*a2==a and b==-a and b2==a-1): ok=False; print('no',tau,s,a,b,s2,a2,b2); break
print('U lemma ok',ok)
