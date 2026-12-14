# Is the fuel residual at the last cycle start ~uniform? Compare observed hits of small residuals with Σ 2/cost
import sys; sys.path.insert(0,'.')
from tm import rules1,rules2
from collections import Counter
which=sys.argv[1]; NE=int(sys.argv[2])
rule={'1':rules1,'2':rules2}[which]; c={'1':(0,1,1),'2':(0,2,2)}[which]
resets=0; exp=Counter(); obs=Counter(); dec=Counter(); nlast=0
while resets<NE:
    a,b,w=c
    if a>=1 and w>=2:
        m=min(a,w//2); c=(a-m,b+4*m,w-2*m); continue
    if a==0 and b%2==1 and w>=2:
        k=(b-1)//2; cost=2*k+10
        if w<cost and cost>200:
            nlast+=1; par=w%2
            for r in range(par+2,par+42,2): exp[r]+=2/cost
            if w<par+42: obs[w]+=1
            dec[int(10*w/cost)]+=1
    r=rule(a,b,w)
    if r=='halt': break
    if not (w>=2 and not (a==0 and b%2==0 and w<4)): resets+=1
    c=r
print('machine',which,'last-cycle starts',nlast)
print('deciles of w/cost',[dec[i] for i in range(10)])
print('r  observed  expected(uniform)')
for r in range(2,24): print(r,obs[r],round(exp[r],1))
