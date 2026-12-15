# abstract: can a digit list stay at <=LMAX digits for many sweeps?
import itertools,collections,sys
from macro import odds_split, stepD, rawD
LMAX=int(sys.argv[1]) if len(sys.argv)>1 else 3
def cstep(ds):
    pre,ks=odds_split(ds)
    if not pre: return None      # all-odd: left-end rule (level change / r rules, length +>=2 or reset)
    b=pre[-1]; Y=pre[:-1]
    if Y:
        a=Y[-1]; Y=Y[:-1]
        if b==0: return stepD(Y,a+1,ks)
        i=(b-2)//2; return stepD(Y+[a+1]+[0]*(2*i+1),0,ks)
    if b==0: return rawD(ks)
    i=(b-2)//2; return stepD([0]*(2*i+1),0,ks)
APP=[()]+[t for n in (1,2) for t in itertools.product((0,1),repeat=n)]
def succ(ds):
    c=cstep(ds)
    if c is None: return
    for a in APP:
        n=c+list(a)
        if len(n)<=LMAX: yield tuple(n)
        if n and len(n)+1<=LMAX: yield tuple(n[:-1]+[n[-1]+1,0])   # Q op
starts=[tuple([0]*(2*j+1)) for j in range(2) if 2*j+1<=LMAX]
# longest path length via BFS layers, detect cycles
seen={}; frontier=set(starts); depth=0; allst=set(starts)
while frontier and depth<200:
    nxt=set()
    for s in frontier:
        for t in succ(list(s)): nxt.add(t)
    depth+=1; allst|=nxt; frontier=nxt
    if depth<=40 or depth%20==0: print(depth,len(frontier),max((max(s) if s else 0) for s in frontier) if frontier else None)
print('final depth',depth,'states',len(allst))
