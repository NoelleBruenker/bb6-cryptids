from conc import *
import sys
pad=40
def endpiece(right, maxsteps=200):
    s="1 1 1 1 1 1 1 1 1 A> "+right
    L=9
    res=run(s,lambda t,p,st,k: k>0 and st in('E','F'),maxsteps=maxsteps)
    if res is None: return None
    tape,pos,st,k=res
    return k,show(tape,pos,st,pad,pad+40)
for right in ["0 0 1 0 0 0 1 0 1 0 1 0 1 0","0 0 1 0 1 0 1 0 0 0 1 0","0 0 1 0 1 0 0 0 1 0","0 0 1 1 0 1 0 1 0 0 0 1 0","0 0 1 0 1 1 0 1 0 0 0"]:
    print(right,'->',endpiece(right))
