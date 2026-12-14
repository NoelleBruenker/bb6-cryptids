# track tape length T=2a+b+w+1 at resets, epoch parity, and halting-chance heuristic
import sys,math; sys.path.insert(0,'.')
from tm import rules1,rules2
which=sys.argv[1]; NE=int(sys.argv[2])
rule={'1':rules1,'2':rules2}[which]; c={'1':(0,1,1),'2':(0,2,2)}[which]
resets=0; Ts=[]; evens=[]; ph=0.0; macro=0
checkpoints=set(int(10**(x/4)) for x in range(4,40))
while resets<NE:
    a,b,w=c
    if a>=1 and w>=2:
        m=min(a,w//2); c=(a-m,b+4*m,w-2*m); macro+=m; continue
    if a==0 and b%2==1 and w>=2 and w%2==0:
        k=(b-1)//2; cost=2*k+10
        if w<cost: ph+=2.0/cost
    r=rule(a,b,w); macro+=1
    if r=='halt': print('HALT',resets,c); break
    if not (w>=2 and not (a==0 and b%2==0 and w<4)):
        resets+=1
        if r[2]%2==0: evens.append((resets,2*a+b+w+1))
        if resets in checkpoints: Ts.append((resets,2*a+b+w+1,macro))
    c=r
print('machine',which,'resets',resets,'even epochs',len(evens),'Σ halt-chance',ph)
for n,T,m in Ts: print(f'n={n:>9} T={T:>10} log(T)/log(n)={math.log(T)/math.log(n):.3f} macrosteps={m}')
print('last evens',evens[-8:])
