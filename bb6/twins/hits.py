# run the accelerated map; log every even-epoch entry D(0,2k+1,1) and check k against the halting set H
import sys,time; sys.path.insert(0,'.')
from tm import rules1,rules2
which=sys.argv[1]; NE=int(sys.argv[2])
rule={'1':rules1,'2':rules2}[which]; c={'1':(0,1,1),'2':(0,2,2)}[which]
cc,dd={'1':(6,7),'2':(10,8)}[which]
def inH(k):
    for n in range(0,k.bit_length()+2):
        if cc*2**n-n-dd==k: return True
    return False
def nearest(k):
    best=None
    for n in range(0,k.bit_length()+3):
        h=cc*2**n-n-dd
        if h>=0 and (best is None or abs(h-k)<abs(best-k)): best=h
    return best
resets=0; ent=[]; t0=time.time()
while resets<NE:
    a,b,w=c
    if a>=1 and w>=2:
        m=min(a,w//2); c=(a-m,b+4*m,w-2*m); continue
    if a==0 and b%2==1 and w==1:
        k=(b-1)//2; ent.append((resets,k,inH(k),nearest(k)))
    r=rule(a,b,w)
    if r=='halt': print('HALT',resets,c); break
    if not (w>=2 and not (a==0 and b%2==0 and w<4)): resets+=1
    c=r
print('M'+which,'resets',resets,'final',tuple(x.bit_length() for x in c),'bits; time',round(time.time()-t0))
for e in ent: print('  even-epoch entry at reset',e[0],'k=',e[1],'in H:',e[2],'nearest H:',e[3])
