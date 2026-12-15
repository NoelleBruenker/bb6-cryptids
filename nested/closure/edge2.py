import re
from fz import TR
from macro import cfg
DG=r'(?:0(?:111)*11)'
def run(c,maxs=10**6):
    L,s,R=c; tape=list(L+R+'0'*40); pos=len(L); st=s
    for n in range(1,maxs):
        if pos>=len(tape)-3: tape+=['0']*64
        if pos<0: tape.insert(0,'0'); pos=0
        b=int(tape[pos]); tr=TR[st,b]
        if tr is None: return ('HALT',n)
        w,d,ns=tr; tape[pos]=str(w); pos+=d; st=ns
        if st=='D' and tape[pos]=='0':
            left=''.join(tape[:pos]).lstrip('0'); right=''.join(tape[pos+1:]).rstrip('0')
            m=re.fullmatch(r'(1+?)('+DG+r'*)',left)
            if m and len(m.group(1))%3==0 and (right.startswith('001') or right==''):
                ds=[(len(x)-3)//3 for x in re.findall(r'01+',m.group(2))]
                return ('C',len(m.group(1)),ds,right,n)
for ds in ([1,1,1,1,1,1],[3,1,1,1,1,1],[1],[2,1],[0,1,1],[1,1,0,1]):
  for h in (1,4,7):
    print(ds,h,run(cfg('Aw',3,ds,'0'+'10'*h)))
