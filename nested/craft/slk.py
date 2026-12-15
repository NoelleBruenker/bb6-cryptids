import sys
spec='1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD---'.split('_')
TM={}
for s,tr in enumerate(spec):
    for b in (0,1):
        t=tr[3*b:3*b+3]
        TM[(s,b)]=None if t[2]=='-' else (int(t[0]),t[1],ord(t[2])-65)
k=int(sys.argv[1]); steps=int(sys.argv[2])
# seed F from real run
from collections import defaultdict
tape=defaultdict(int); p=0; s=0; FL=set(); FR=set()
lo=hi=0
for i in range(steps):
    if i%997==0:
        Ls=''.join(str(tape[x]) for x in range(lo-k,p)); Rs=''.join(str(tape[x]) for x in range(p,hi+k+1))
        for j in range(len(Ls)-k+1): FL.add(Ls[j:j+k])
        for j in range(len(Rs)-k+1): FR.add(Rs[j:j+k])
    b=tape[p]; w,d,ns=TM[(s,b)]; tape[p]=w; p+=1 if d=='R' else -1; s=ns; lo=min(lo,p); hi=max(hi,p)
FL.add('0'*k); FR.add('0'*k)
print('seed',len(FL),len(FR),flush=True)
def closure():
    seen=set(); todo=[]
    def add(c):
        if c not in seen: seen.add(c); todo.append(c)
    add(('0'*(k-1),0,'0'*(k-1)))
    while todo:
        lw,s,rw=todo.pop()
        c=int(rw[0]); t=TM[(s,c)]
        if t is None: return ('HALT',(lw,s,rw),len(seen))
        w,d,ns=t
        if d=='R':
            win=lw+str(w)
            if win not in FL: return ('GROW','L',win)
            lw2=win[1:]
            for a in '01':
                if rw+a in FR: add((lw2,ns,rw[1:]+a))
        else:
            h=lw[-1]
            nr=h+str(w)+rw[1:]  # length k
            if nr not in FR: return ('GROW','R',nr)
            for x in '01':
                if rw+x in FR and str(w)+rw[1:]+x not in FR: return ('GROW','R',str(w)+rw[1:]+x)
            for a in '01':
                if a+lw in FL: add(((a+lw)[:-1],ns,nr[:k-1]))
    return ('CLOSED',len(seen))
it=0
while True:
    it+=1
    r=closure()
    if r[0]=='GROW':
        (FL if r[1]=='L' else FR).add(r[2]); continue
    print('k',k,'iters',it,r,'|FL|',len(FL),'|FR|',len(FR)); break
print('FL',sorted(FL)); print('FR',sorted(FR))
# consistency: concrete run states should be in seen
def closure_seen():
    seen=set(); todo=[]
    def add(c):
        if c not in seen: seen.add(c); todo.append(c)
    add(('0'*(k-1),0,'0'*(k-1)))
    while todo:
        lw,s,rw=todo.pop()
        c=int(rw[0]); w,d,ns=TM[(s,c)]
        if d=='R':
            win=lw+str(w); lw2=win[1:]
            for a in '01':
                if rw+a in FR: add((lw2,ns,rw[1:]+a))
        else:
            nr=lw[-1]+str(w)+rw[1:]
            for a in '01':
                if a+lw in FL: add(((a+lw)[:-1],ns,nr[:k-1]))
    return seen
S=closure_seen()
tape=defaultdict(int); p=0; s=0; bad=0
for i in range(3000000):
    lw=''.join(str(tape[x]) for x in range(p-k+1,p)); rw=''.join(str(tape[x]) for x in range(p,p+k-1))
    if (lw,s,rw) not in S: bad+=1; 
    if bad==1 and (lw,s,rw) not in S: print('NOT IN',i,(lw,s,rw)); bad+=1
    b=tape[p]; w,d,ns=TM[(s,b)]; tape[p]=w; p+=1 if d=='R' else -1; s=ns
print('bad',bad)
