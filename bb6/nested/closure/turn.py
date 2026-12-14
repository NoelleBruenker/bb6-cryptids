import re, random, sys, collections
from fz import TR, enc
D=r'(?:0(?:111)*11)'
def turnaround(S, T, maxs=200000):
    """From post-core (111 L' A> T with 1^5 L'=[S] over raw 3), run TM until the next C (D on 0, left = 1^r digits) or blank-end P."""
    E='111'+enc(S); L=E[:-5]+'111'
    tape=list(L+T+'0'*30); pos=len(L); st='A'; base=0
    for n in range(1,maxs):
        b=int(tape[pos]); tr=TR[st,b]
        if tr is None: return ('HALT',)
        w,d,ns=tr; tape[pos]=str(w); pos+=d; st=ns
        if pos>=len(tape)-5: tape+=['0']*30
        if st=='D' and tape[pos]=='0':
            left=''.join(tape[:pos]).lstrip('0')
            m=re.fullmatch(r'(1+?)('+D+r'*)',left)
            if m:
                ds=[ (len(x)-1-2)//3 for x in re.findall(r'01+',m.group(2))]
                return (n,len(m.group(1)),ds,''.join(tape[pos+1:]).rstrip('0'))
    return ('MAX',)
