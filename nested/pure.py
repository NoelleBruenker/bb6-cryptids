from msim import cstep
import sys
for m in range(1,10):
    r,D=3,[0]*m; ev=[]
    for n in range(1,200000):
        c=cstep(r,D)
        if c is None: ev.append((n,r,'BIG')); break
        r,D=c
        if all(d%2 for d in D): ev.append((n,r,len(D)))
    print(m, ev[:12])
