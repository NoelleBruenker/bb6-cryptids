import sys,re
def parse(m):
    T={}
    for s,g in enumerate(m.split('_')):
        for b in range(2):
            x=g[3*b:3*b+3]
            T[(s,b)]=None if x[2]=='-' else (int(x[0]),1 if x[1]=='R' else -1,ord(x[2])-65)
    return T
M1="1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD---"
T=parse(M1)
def build(r,ds,tail="01"):
    t=[1]*r
    for d in ds: t+= [0]+[1]*(3*d+2)
    t+=[int(c) for c in tail]
    return t
class TM:
    def __init__(s,tape,pos,st,off=10):
        s.t=dict(enumerate(tape)); s.p=pos; s.s=st; s.n=0
    def step(s):
        b=s.t.get(s.p,0); x=T[(s.s,b)]
        if x is None: return False
        w,mv,ns=x; s.t[s.p]=w; s.p+=mv; s.s=ns; s.n+=1; return True
    def show(s,lo=None,hi=None):
        ks=[k for k,v in s.t.items() if v]+[s.p]
        lo=min(ks) if lo is None else lo; hi=max(ks) if hi is None else hi
        out=""
        for i in range(lo,hi+1):
            if i==s.p: out+="[%s]"%"ABCDEF"[s.s]
            out+=str(s.t.get(i,0))
        return out
def rle(x):
    return " ".join(("%s^%d"%(m.group(0)[0],len(m.group(0))) if len(m.group(0))>1 else m.group(0)) for m in re.finditer(r"0+|1+|\[.\]",x))
