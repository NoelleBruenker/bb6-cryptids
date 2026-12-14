from msim import cstep
import itertools
from collections import defaultdict
def T(r,D,lim=10**6):
    D=list(D)
    for n in range(lim):
        if D and all(d%2 for d in D): return n
        c=cstep(r,D)
        if c is None: return None
        r,D=c
    return None
res={}
for L in range(1,6):
    for D in itertools.product(range(5),repeat=L):
        t=T(3,D)
        res[D]=t
# try linear functional mod 2 over digits from the right: sum c_i(d_i) ...
import random
# show small table
for D in sorted(res, key=lambda x:(len(x),x))[:60]:
    print(D, res[D], res[D]%2 if res[D] is not None else None)
def pred(D):
    for d in reversed(D):
        if d!=1: return 1 if d==0 else 0
    return 0
bad=[(D,t) for D,t in res.items() if t is not None and t%2!=pred(D)]
print('checked',sum(1 for t in res.values() if t is not None),'bad',len(bad),bad[:10])
