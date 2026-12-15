import re, random, sys, collections
from macro import step, Gap, cfg
from fz import TR
DG=r'(?:0(?:111)*11)'
class Halt(Exception): pass
def tm_to_C(c, maxs=5_000_000):
    L,s,R=c; tape=list(L+R+'0'*40); pos=len(L); st=s
    for n in range(1,maxs):
        if pos>=len(tape)-3: tape+=['0']*64
        if pos<0: tape.insert(0,'0'); pos=0
        b=int(tape[pos]); tr=TR[st,b]
        if tr is None: raise Halt(n)
        w,d,ns=tr; tape[pos]=str(w); pos+=d; st=ns
        if st=='D' and tape[pos]=='0':
            left=''.join(tape[:pos]).lstrip('0')
            m=re.fullmatch(r'(1+?)('+DG+r'*)',left)
            if m and len(m.group(1))%3==0:
                ds=[(len(x)-3)//3 for x in re.findall(r'01+',m.group(2))]
                return ('C',len(m.group(1)),ds,''.join(tape[pos+1:]).rstrip('0'))
    return None
FB=collections.Counter()
def fstep(st):
    try: return step(st)
    except Gap as g:
        FB[str(g)[:12]]+=1
        nx=tm_to_C(cfg(*st))
        if nx is None: raise Gap('no C')
        return nx
