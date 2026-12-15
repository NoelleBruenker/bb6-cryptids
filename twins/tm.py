# shared helpers: raw TM + D(a,b,w) parsing.  D(a,b,w) = 0^inf (10)^a 1^b D> 1^{w+1} 0^inf
M1="1RB1RD_0LC1RA_0RA1LC_1RA1LE_1RF0LD_---0RE"
M2="1RB1RD_0LC1RA_1RA1LC_0RB1LE_1RF0LD_---0RE"
def parse_tm(TM):
    tr={}
    for i,s in enumerate(TM.split('_')):
        for r in (0,1):
            t=s[3*r:3*r+3]
            tr[(i,r)]=None if t[0]=='-' else (int(t[0]),1 if t[1]=='R' else -1,ord(t[2])-65)
    return tr
D=3
def rules1(a,b,w):
    if a==0 and b%2==1:
        k=(b-1)//2
        return (0,1,2*k+2*w+2) if w<=1 else (0,b+3,w-2)
    if a==0:
        k=(b-2)//2
        if w==0: return 'halt'
        return (k+1,1,2*w-1) if w<=3 else (k+1,5,w-4)
    assert b%2==1
    k=(b-1)//2
    return (a-1,1,2*k+2*w+3) if w<=1 else (a-1,b+4,w-2)
def rules2(a,b,w):
    if a==0 and b%2==1:
        k=(b-1)//2
        if w==0: return (0,2,2*k+2)
        if w==1: return (0,2,2*k+4)
        return (0,b+3,w-2)
    if a==0:
        k=(b-2)//2
        if w==0: return 'halt'
        return (k,3,2*w-1) if w<=3 else (k+1,5,w-4)
    assert b%2==1
    k=(b-1)//2
    if w>=2: return (a-1,b+4,w-2)
    if a==1: return (0,2,2*k+3+2*w)
    return (a-2,3,2*k+3+2*w)
def build(a,b,w,L):
    tape=bytearray(L); h=L//2-(2*a+b)
    p=h
    for i in range(a): tape[p]=1; p+=2
    for i in range(b): tape[p]=1; p+=1
    head=p
    for i in range(w+1): tape[p]=1; p+=1
    return tape,head,h,p
def parse(tape,head,lo,hi):
    # lo..hi bounds of visited region
    if not tape[head]: return None
    j=head
    while j<=hi and tape[j]: j+=1
    if any(tape[j:hi+1]): return None
    w=j-head-1
    s=tape[lo:head]
    i=0
    while i<len(s) and s[i]==0: i+=1
    s=s[i:]; a=0; i=0
    while i+1<len(s) and s[i]==1 and s[i+1]==0: a+=1; i+=2
    r=s[i:]
    if len(r)==0 or 0 in r: return None
    return (a,len(r),w)
