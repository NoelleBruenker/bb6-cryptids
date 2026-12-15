# heuristic halting estimate.
# Halting needs (i) an odd-fuel epoch whose fuel runs out exactly at a cycle start D(0,odd,1)  [prob p ~ 2/cost]
# then (ii) the resulting even-fuel epoch hits cycle start D(0,odd,2) exactly            [prob q ~ 2/cost]
# We accumulate p over odd epochs (compare to observed # of even epochs) and p*q (halt chance).
import sys,math; sys.path.insert(0,'.')
from tm import rules1,rules2
which=sys.argv[1]; NE=int(sys.argv[2])
rule={'1':rules1,'2':rules2}[which]; c={'1':(0,1,1),'2':(0,2,2)}[which]
def q_even(k):
    # hypothetical even epoch entered from cycle-start D(0,2k+1,1): return 2/cost of the cycle where fuel runs out
    if which=='1': kk,W=0,2*k+4          # D(0,1,2k+4) is a cycle start
    else: kk,W=4,2*k+4-6                 # D(0,2,2k+4)->D(1,5,2k)->D(0,9,2k-2): cycle start k=4
    while W>=2*kk+10: W-=2*kk+10; kk=2*kk+6
    return 2.0/(2*kk+10)
resets=0; Sp=0.0; Spq=0.0; nev=0; rows=[]; marks=set(int(10**(x/2)) for x in range(2,20))
cur_p=0.0
while resets<NE:
    a,b,w=c
    if a>=1 and w>=2:
        m=min(a,w//2); c=(a-m,b+4*m,w-2*m); continue
    if a==0 and b%2==1 and w>=2:
        k=(b-1)//2; cost=2*k+10
        if w<cost and w%2==1:      # last cycle of an odd epoch: chance residual is exactly 1
            k2=2*k+6
            p=2.0/cost; Sp+=p; Spq+=p*q_even(k2)
    r=rule(a,b,w)
    if r=='halt': print('HALT',resets,c); break
    if not (w>=2 and not (a==0 and b%2==0 and w<4)):
        resets+=1
        if r[2]%2==0: nev+=1
        if resets in marks: rows.append((resets,2*a+b+w+1,Sp,nev,Spq))
    c=r
print('machine',which)
prev=None
for n,T,sp,ne,spq in rows:
    print(f'n={n:>8} T={T:>9}  Σp={sp:8.3f} evens={ne:3d}  Σpq={spq:.6f}')
# tail fit: Σpq increments between decades * n
for (n1,_,_,_,a1),(n2,_,_,_,a2) in zip(rows,rows[1:]):
    pass
d=[(rows[i][0],(rows[i+1][4]-rows[i][4])) for i in range(len(rows)-1)]
print('increments of Σpq per half-decade:',[f'{x:.2e}' for _,x in d[-8:]])
