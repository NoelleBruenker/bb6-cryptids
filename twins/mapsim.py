# accelerated map sim: epochs between "reset" rules; tracks halting chance heuristic
import sys,math; sys.path.insert(0,'.')
from tm import rules1,rules2
which=sys.argv[1]; NE=int(sys.argv[2])
rule={'1':rules1,'2':rules2}[which]; c={'1':(0,1,1),'2':(0,2,2)}[which]
def L2(x): return x.bit_length() if x>0 else 0
log=[]  # per epoch: (log2 w at start, parity, log2 b at exhaustion, P_halt estimate, kind)
epoch_w=c[2]; ph=0.0; steps=0; resets=0
while resets<NE:
    a,b,w=c
    # accelerate the countdown
    if a>=1 and w>=2:
        m=min(a,w//2); c=(a-m,b+4*m,w-2*m); continue
    if a==0 and b%2==1 and w>=2:
        # cycle start: halt iff w==2 exactly. heuristic: if this is last cycle (w < full cost) & parity even, chance 2/cost
        k=(b-1)//2; cost=2*k+10
        if w<cost and w%2==0: ph+=2.0/cost if cost<1e300 else 0.0
    r=rule(a,b,w)
    if r=='halt': print('HALT at reset',resets,c); break
    # was this a reset? (core rules never lower b except going to a>=1 with b=5)
    core = (w>=2 and not (a==0 and b%2==0 and w<4))
    if not core:
        resets+=1
        log.append((L2(epoch_w),epoch_w%2,L2(b),a,r[2]%2))
        epoch_w=r[2]
    c=r
print('machine',which,'resets',resets,'final log2 w',L2(c[2]),'log2 b',L2(c[1]),'Σ halt-chance est',ph)
import statistics as S
lw=[x[0] for x in log]
d=[lw[i+1]-lw[i] for i in range(len(lw)-1)]
q=len(d)//4
print('mean dlog2w/reset',S.mean(d),'sd',S.pstdev(d),'quarters',[round(S.mean(d[i*q:(i+1)*q]),3) for i in range(4)])
print('min log2w after reset 50',min(lw[50:]))
par=[x[1] for x in log]; print('fraction even-w epochs',sum(1-p for p in par)/len(par))
# transition stats of parity
from collections import Counter
print('parity transitions',Counter(zip(par,par[1:])))
print('first 30 epochs (log2w,par)',[(x[0],x[1]) for x in log[:30]])
