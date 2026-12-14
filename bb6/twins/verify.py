import sys; sys.path.insert(0,'.')
from tm import *
which=sys.argv[1]; TM={'1':M1,'2':M2}[which]; rule={'1':rules1,'2':rules2}[which]
tr=parse_tm(TM)
def run(cfg,target,maxs=2*10**6):
    a,b,w=cfg; L=20000
    tape,head,lo,hi=build(a,b,w,L); st=D
    seen=[]
    for s in range(maxs):
        t=tr[(st,tape[head])]
        if t is None: return 'halt',seen
        tape[head],d,st=t; head+=d
        if head<lo: lo=head
        if head>hi: hi=head
        if st==D:
            p=parse(tape,head,lo,hi)
            if p:
                seen.append(p)
                if p==target: return p,seen
    return None,seen
bad=n=0;extra=0
for a in range(0,25):
  for b in range(1,50):
    if a>=1 and b%2==0: continue
    for w in range(0,50):
        exp=rule(a,b,w); n+=1
        got,seen=run((a,b,w),exp)
        if got!=exp: bad+=1; print('BAD',(a,b,w),exp,got,seen[:3])
        elif len(seen)>1: extra+=1
print(TM,'checked',n,'bad',bad,'(passed through intermediate D-configs:',extra,')')
