# Resolve a gap by raw TM steps only until the FIRST configuration that is a macro state of any kind
# (C, PC/Aw, Dp, Yg, Xw, P, Q), instead of running on to the next C. Returns (macro_state, lo, hi, steps)
# with lo/hi the leftmost/rightmost head offsets visited relative to the start.
import re
from fz import TR
from macro import cfg
def parse_left(left):
    m=re.fullmatch(r'(1+?)((?:01*)*)',left)
    if not m or len(m.group(1))%3: return None
    r=len(m.group(1)); blocks=[len(b)-1 for b in re.findall(r'01*',m.group(2))]
    return r,blocks
def classify(tape,pos,state,ext=60):
    left=''.join(tape[:pos]).lstrip('0')
    p=parse_left(left)
    if p is None: return None
    r,bl=p
    if any(n%3!=2 for n in bl[:-1]): return None
    right=''.join(tape[pos:]).rstrip('0')
    if not bl:
        return ('C',r,[],right[1:]) if state=='D' and tape[pos]=='0' else None
    last=bl[-1]; ds=[(n-2)//3 for n in bl[:-1]]
    if state=='D' and tape[pos]=='0' and last%3==2: return ('C',r,ds+[(last-2)//3],right[1:])
    if state=='A' and last==3: return ('Aw',r,ds,right)
    if state=='A' and last%3==0 and last>=3: return ('PC',r,ds+[last//3],right)
    if state=='D' and last==3: return ('Dp',r,ds,right)
    if state=='E' and last==2: return ('Xw',r,ds,right)
    if state=='B' and last==1 and not right: return ('P',r,ds,'')
    if state=='B' and last==4 and not right: return ('Q',r,ds,'')
    if state=='F' and False: pass
    return None
def classify_yg(tape,pos,state):
    # Yg: left = E + '01110', state F
    if state!='F' or pos<1 or tape[pos-1]!='0': return None
    left=''.join(tape[:pos-1]).lstrip('0'); p=parse_left(left)
    if p is None: return None
    r,bl=p
    if not bl or bl[-1]!=3 or any(n%3!=2 for n in bl[:-1]): return None
    return ('Yg',r,[(n-2)//3 for n in bl[:-1]],''.join(tape[pos:]).rstrip('0'))
def tm_to_macro(st, maxs=100000):
    L,s,R=cfg(*st); tape=list(L+R+'0'*200); pos=len(L); p0=pos; lo=hi=0; state=s
    for n in range(1,maxs):
        b=int(tape[pos]); tr=TR[state,b]
        if tr is None: raise RuntimeError('HALT')
        w,d,ns=tr; tape[pos]=str(w); pos+=d; state=ns
        lo=min(lo,pos-p0); hi=max(hi,pos-p0)
        if pos>=len(tape)-5: tape+=['0']*100
        c=classify(tape,pos,state) or classify_yg(tape,pos,state)
        if c: return c,lo,hi,n
    return None
