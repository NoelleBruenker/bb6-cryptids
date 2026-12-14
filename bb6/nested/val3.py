import sys
from oracle import encode
from tm import TM
from ms import macro_run
from msim2 import rule, parse, canon
from collections import Counter
def tmseq(tape_args=None,r=None,ds=None,N=10**6):
    out=[]
    def cb(n,st):
        ph,r_,D,lt,pre,ws=st
        R=pre+''.join(w[1:] if isinstance(w,str) else '00'+'10'*w for w in ws)
        out.append((n,ph,r_,D,R))
    if tape_args is not None:
        t,p,s=encode(*tape_args); m=TM(t,p,s); macro_run(0,[],N,tape=m,cb=cb)
    else: macro_run(r,ds,N,cb=cb)
    return out
def check(seq,C,EX):
    prev=None
    for n,ph,r,D,R in seq:
        cur=(ph,r,tuple(D),R.rstrip('0'))
        if prev is not None:
            A=parse(*prev)
            if A is None: C['unparsed',prev[0]]+=1; EX.setdefault(('unparsed',prev[0]),prev)
            else:
                p=rule(A)
                if p is None: C['none',A[0],A[3][0]]+=1; EX.setdefault(('none',A[0],A[3][0]),A)
                elif canon(p[1])==cur: C['ok']+=1
                else: C['bad',p[0]]+=1; EX.setdefault(('bad',p[0]),(A,p,cur))
        prev=(ph,r,tuple(D),R)
if __name__=='__main__':
    C=Counter(); EX={}
    for a in sys.argv[1:]:
        check(tmseq(tape_args=eval(a),N=400000),C,EX)
    print(dict(C))
    for k,v in EX.items(): print(k,str(v)[:400])
