import re
from tm import *
def tok(s):
    # s: string of 0/1 with head marker like 'B>' inserted before cell
    return re.sub(r"(0+|1+)", lambda m: (m.group(0)[0]+"^%d"%len(m.group(0))+" ") if len(m.group(0))>1 else m.group(0)+" ", s)
def snap(m, lo=None, hi=None):
    ks=[k for k,v in m.t.items() if v]+[m.p]
    lo=min(ks) if lo is None else lo; hi=max(ks)+1 if hi is None else hi
    s=""
    for i in range(lo,hi+1):
        if i==m.p: s+=" %s> "%"ABCDEF"[m.s]
        s+=str(m.t.get(i,0))
    return " ".join(tok(s).split())
