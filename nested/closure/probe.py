from macro import *
from fz import TR
import sys
def canon_find(c0, maxs=3000):
    """run TM from config, return first macro-canonical config reached (C/P/Q/Dp/Yg/Xw/Aw-like) via matching cfg forms"""
    L,s,R=c0; tape=list(L+R+'0'*40); pos=len(L); st=s
    import re
    D=r'(?:0(?:111)*11)'
    for n in range(1,maxs):
        b=int(tape[pos]); tr=TR[st,b]
        if tr is None: return 'HALT'
        w,d,ns=tr; tape[pos]=str(w); pos+=d; st=ns
        if pos>=len(tape)-5: tape+=['0']*20
        left=''.join(tape[:pos]).lstrip('0'); right=''.join(tape[pos:]).rstrip('0')
        m=re.fullmatch(r'(1+?)('+D+r'*)',left)
        if st=='D' and tape[pos]=='0' and m and n>1:
            return (n,'C',len(m.group(1)),right[1:])
    return None
for R in sys.argv[1:]:
    print(R, canon_find(cfg('Yg',3,[1,2,1,1],R)))
