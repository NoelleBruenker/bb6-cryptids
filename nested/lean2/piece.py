"""find local pieces: run concrete TM from 'Lstr STATE> Rstr' with several random tails; stop at predicate; report window"""
from conc import *
import random
pad=60
def find(lstr, st, rstr, stop, tails=5, maxsteps=5000, seed=1):
    random.seed(seed); outs=set()
    for _ in range(tails):
        tail=' '.join(random.choice(['0 0 1 0 1 0','0 0 1 0 1 0 1 0 1 0 1 0 1 0 1 0','0 0 1 0']) for _ in range(3))
        ltail=' '.join(random.choice(['0 1 1','0 1 1 1 1 1','0 1 1 1 1 1 1 1 1']) for _ in range(3))
        s='1 1 1 '+ltail+' '+lstr+' '+st+'> '+rstr+' '+tail
        left,_,right=parse(s); nl=len(left)-len(lstr.split()); nr0=len(rstr.split())
        res=run(s,lambda t,p,q,k: stop(t,p,q,k,pad+len(left)),maxsteps=maxsteps,pad=pad)
        if res is None: outs.add(None); continue
        tape,pos,q,k=res
        # window: from start of lstr to end of rstr region (assume untouched outside)
        lo=pad+nl; hi=pad+len(left)+nr0
        outs.add((k, ''.join(map(str,tape[lo:pos])), q, ''.join(map(str,tape[pos:hi])), tape[:lo]==[0]*pad+left[:nl] if False else None))
    return outs
