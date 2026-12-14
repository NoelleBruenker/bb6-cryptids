from msim import cstep
import itertools
def T(r,D,lim=10**6):
    D=list(D)
    for n in range(lim):
        if D and all(d%2 for d in D): return n
        c=cstep(r,D)
        if c is None: return None
        r,D=c
    return None
# single digit at various positions
for L in range(1,5):
    for d in range(0,6):
        for pos in range(L):
            D=[1]*L; D[pos]=d
            print(L,pos,d,T(3,D))
