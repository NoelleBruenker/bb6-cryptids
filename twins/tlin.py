# how exact is T≈4n? print T-4n and per-reset-type increments
import sys; sys.path.insert(0,'.')
from tm import rules1,rules2
from collections import Counter,defaultdict
which=sys.argv[1]; NE=int(sys.argv[2])
rule={'1':rules1,'2':rules2}[which]; c={'1':(0,1,1),'2':(0,2,2)}[which]
T=lambda c:2*c[0]+c[1]+c[2]+1
resets=0; lastT=T(c); inc=Counter(); kinds=Counter(); dev=[]
while resets<NE:
    a,b,w=c
    if a>=1 and w>=2:
        m=min(a,w//2); c=(a-m,b+4*m,w-2*m); continue
    r=rule(a,b,w)
    if not (w>=2 and not (a==0 and b%2==0 and w<4)):
        resets+=1
        kind=('a0odd' if b%2 else 'a0even') if a==0 else ('a1' if a==1 else 'a>=2')
        kind+=f',w={w}'; kinds[kind]+=1
        inc[T(r)-lastT]+=1; lastT=T(r)
        if resets%(NE//10)==0: dev.append((resets,T(r)-4*resets))
    c=r
print('M'+which,'T-4n at checkpoints',dev)
print(' epoch T-increment distribution',sorted(inc.items())[:15], '...')
print(' reset kinds',kinds.most_common())
