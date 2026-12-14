import sys; sys.path.insert(0,'.')
from tm import rules1,rules2
which=sys.argv[1]; NE=int(sys.argv[2])
rule={'1':rules1,'2':rules2}[which]; c={'1':(0,1,1),'2':(0,2,2)}[which]
T=lambda c:2*c[0]+c[1]+c[2]+1
resets=0; lastT=T(c); seq=[]; cfg=[]
while resets<NE:
    a,b,w=c
    if a>=1 and w>=2:
        m=min(a,w//2); c=(a-m,b+4*m,w-2*m); continue
    r=rule(a,b,w)
    if not (w>=2 and not (a==0 and b%2==0 and w<4)):
        resets+=1; seq.append((T(r)-lastT)//2); lastT=T(r); cfg.append(r)
    c=r
print('M'+which,''.join(str(min(x,9)) for x in seq[:300]))
for x in cfg[200:230]: print(x)
