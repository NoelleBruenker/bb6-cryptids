# Instrumented gap resolution: record, per macro kind, the max number of TM steps, the max excursion left of the start
# position and right of it, over every gap met by the closure checks (fcexact over 0..2 words) and the window trees.
import collections,re,sys
import full
from fz import TR
STAT=collections.defaultdict(lambda:[0,0,0,0])
def tm_to_C(c, maxs=5_000_000, kind='?'):
    L,s,R=c; tape=list(L+R+'0'*40); pos=len(L); st=s; p0=pos; lo=0; hi=0
    for n in range(1,maxs):
        if pos>=len(tape)-3: tape+=['0']*64
        if pos<0: tape.insert(0,'0'); pos+=1; p0+=1
        b=int(tape[pos]); tr=TR[st,b]
        if tr is None: raise full.Halt(n)
        w,d,ns=tr; tape[pos]=str(w); pos+=d; st=ns
        lo=min(lo,pos-p0); hi=max(hi,pos-p0)
        if st=='D' and tape[pos]=='0':
            left=''.join(tape[:pos]).lstrip('0')
            m=re.fullmatch(r'(1+?)('+full.DG+r'*)',left)
            if m and len(m.group(1))%3==0:
                k=(s,len(L)-len(L.rstrip('01')) )
                S=STAT[s]; S[0]=max(S[0],n); S[1]=min(S[1],lo); S[2]=max(S[2],hi); S[3]+=1
                ds=[(len(x)-3)//3 for x in re.findall(r'01+',m.group(2))]
                return ('C',len(m.group(1)),ds,''.join(tape[pos+1:]).rstrip('0'))
    return None
full.tm_to_C=tm_to_C
