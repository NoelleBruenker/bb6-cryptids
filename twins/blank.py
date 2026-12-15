import sys; sys.path.insert(0,'.')
from tm import *
which=sys.argv[1]; N=int(sys.argv[2])
TM={'1':M1,'2':M2}[which]; rule={'1':rules1,'2':rules2}[which]
start={'1':(0,1,1),'2':(0,2,2)}[which]
tr=parse_tm(TM); L=2000000; tape=bytearray(L); head=lo=hi=L//2; st=0; seen=[]
for s in range(N):
    t=tr[(st,tape[head])]
    if t is None: print('HALT',s); break
    tape[head],d,st=t; head+=d
    if head<lo: lo=head
    if head>hi: hi=head
    if st==D and tape[head-1]==1:
        p=parse(tape,head,lo,hi)
        if p: seen.append((s+1,p))
c=start; ok=0
for s,p in seen:
    if p!=c: print('MISMATCH at step',s,p,'expected',c); break
    ok+=1; c=rule(*c)
print(TM,'first',seen[0],'matched',ok,'of',len(seen),'last',seen[-1])
