import sys
TM="1RB0LF_1LC1RA_0RE0RD_---1LE_1LF1RC_1LC1LA"
tr={}
for i,s in enumerate(TM.split('_')):
    for r in (0,1):
        t=s[3*r:3*r+3]
        tr[(i,r)]=None if t[0]=='-' else (int(t[0]),1 if t[1]=='R' else -1,ord(t[2])-65)
def rule(a,b):
    if b>2*a+2: return (2*a+2,b-2*a-2)
    if b==1: return (2,2*a+2)
    if b==2: return 'halt'
    if b%2==0:
        k=b//2; assert a>=1 and 2<=k<=a+1, (a,b); v=6*a+2*k+2
    else:
        k=(b-1)//2; assert a>=1 and 1<=k<=a,(a,b); v=6*a+2*k+6
    return (v//4, v%4+1)
def parse(tape,h):
    # tape list; need all zeros left of h, then (10)^a 1^b 0...
    if any(tape[LO:h]): return None
    s=''.join(map(str,tape[h:HI+1])).rstrip('0')
    a=0
    while s.startswith('10') and not s.startswith('101') or (s.startswith('10') and s[2:3]=='1' and False):
        break
    # greedy: count leading '10' blocks, rest must be all 1s
    i=0;a=0
    while s[i:i+2]=='10': a+=1;i+=2
    rest=s[i:]
    if rest and set(rest)=={'1'}: return (a,len(rest))
    return None
N=int(sys.argv[1])
if N==0: raise SystemExit
L=4000000;tape=[0]*L;h=L//2;st=0;seen=[];LO=HI=h
E=4
for step in range(N):
    if st==E and tape[h-1]==0:
        lo=h
        # quick check only near-left region: find leftmost 1
        p=parse(tape,h) if step%1==0 else None
        if p: seen.append((step,p))
    t=tr[(st,tape[h])]
    if t is None: print('HALT',step);break
    tape[h],d,st=t; h+=d
    if h<LO: LO=h
    if h>HI: HI=h
# verify
ok=0;bad=0
for (s1,p1),(s2,p2) in zip(seen,seen[1:]):
    r=rule(*p1)
    if r==p2 or (isinstance(r,tuple) and r[0]==0 and rule(*r)==p2) or (p2[0]==0 and rule(*p2)==rule(*p1)): ok+=1
    else: bad+=1; print('mismatch',s1,p1,'->',p2,'rule says',r)
print('configs',len(seen),'first',seen[:12]);print('ok',ok,'bad',bad, 'last',seen[-1])
