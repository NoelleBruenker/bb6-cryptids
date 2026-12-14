# two-sided RLE-window closed tape language check
import sys, itertools
from collections import deque
from tm import parse
M=sys.argv[1]; K=int(sys.argv[2]); C=int(sys.argv[3]); MOD=int(sys.argv[4]); KR=int(sys.argv[5]) if len(sys.argv)>5 else K
T=parse(M)
INF='inf'
def cls_inc(c):
    if c==INF: return INF
    if c+1<C: return c+1
    # class C+r means >=C with (n-C)%MOD==r ; represent as ('m',r)
    return ('m',0)
def inc(c):
    if c==INF: return INF
    if isinstance(c,tuple): return ('m',(c[1]+1)%MOD)
    if c+1<C: return c+1
    return ('m',0)
def mk(Kw):
    init=((0,INF),)
    def delta(s,b):
        sym,c=s[-1]
        if sym==b: return s[:-1]+((b,inc(c)),)
        ns=s+((b,1),)
        if len(ns)>Kw: ns=ns[1:]
        return ns
    return init,delta
def explore(init,delta):
    seen={init};q=deque([init]);pred={}
    while q:
        s=q.popleft()
        for b in (0,1):
            t=delta(s,b); pred.setdefault(t,set()).add((s,b))
            if t not in seen: seen.add(t); q.append(t)
    return seen,pred
Li,Ld=mk(K); Ri,Rd=mk(KR)
Ls,Lp=explore(Li,Ld); Rs,Rp=explore(Ri,Rd)
print("left states",len(Ls),"right states",len(Rs),file=sys.stderr)
start=(Li,0,0,Ri)
seen={start};q=deque([start]);par={start:None}
res="CLOSED"
while q:
    cfg=q.popleft(); l,f,b,r=cfg
    x=T[(f,b)]
    if x is None: res="HALT-REACHABLE";bad=cfg;break
    w,mv,f2=x
    nxt=[]
    if mv==1:
        l2=Ld(l,w)
        for (r2,b2) in Rp.get(r,()): nxt.append((l2,f2,b2,r2))
    else:
        r2=Rd(r,w)
        for (l2,c) in Lp.get(l,()): nxt.append((l2,f2,c,r2))
    for n in nxt:
        if n not in seen: seen.add(n); par[n]=cfg; q.append(n)
print(res,len(seen))
if res!="CLOSED":
    path=[];c=bad
    while c: path.append(c); c=par[c]
    print("depth",len(path))
    for c in reversed(path[-0:][:]): pass
    for c in list(reversed(path)): print(c)
