import sys
from collections import deque
from tm import parse
M=sys.argv[1]; K=int(sys.argv[2]); C=int(sys.argv[3]); MOD=int(sys.argv[4]); AC=int(sys.argv[5]); AMOD=int(sys.argv[6])
T=parse(M)
INF='inf'
def inc(c,cap,mod):
    if c==INF: return INF
    if isinstance(c,tuple): return ('m',(c[1]+1)%mod)
    if c+1<cap: return c+1
    return ('m',0)
def mk():
    init=((),0,INF)
    def delta(s,b):
        toks,cs,cc=s
        if b==cs: return (toks,cs,inc(cc,C,MOD))
        # finalize run (cs,cc)
        if cc==1:
            if toks and toks[-1][0]=='A' and toks[-1][1]!=cs and toks[-1][3]==False:
                # extend alternation: last element type stored in [1]
                _,last,ln,_f=toks[-1]
                toks=toks[:-1]+(('A',cs,inc(ln,AC,AMOD),False),)
            else:
                toks=toks+(('A',cs,1,False),)
        else:
            toks=toks+(('R',cs,cc),)
        if len(toks)>K: toks=toks[-K:]
        return (toks,b,1)
    return init,delta
def explore(init,delta,lim=3_000_000):
    seen={init};q=deque([init]);pred={}
    while q:
        s=q.popleft()
        for b in (0,1):
            t=delta(s,b); pred.setdefault(t,set()).add((s,b))
            if t not in seen:
                seen.add(t); q.append(t)
                if len(seen)>lim: raise SystemExit("too many dfa states")
    return seen,pred
Li,Ld=mk()
Ls,Lp=explore(Li,Ld)
print("dfa states",len(Ls),file=sys.stderr,flush=True)
start=(Li,0,0,Li)
seen={start};q=deque([start]);par={start:None}
res="CLOSED"
while q:
    cfg=q.popleft(); l,f,b,r=cfg
    x=T[(f,b)]
    if x is None: res="HALT-REACHABLE";bad=cfg;break
    w,mv,f2=x
    if mv==1:
        l2=Ld(l,w); nxt=[(l2,f2,b2,r2) for (r2,b2) in Lp.get(r,())]
    else:
        r2=Ld(r,w); nxt=[(l2,f2,c,r2) for (l2,c) in Lp.get(l,())]
    for n in nxt:
        if n not in seen: seen.add(n); par[n]=cfg; q.append(n)
    if len(seen)>20_000_000: res="TOOBIG";bad=cfg;break
print(res,len(seen),flush=True)
if res!="CLOSED":
    path=[];c=bad
    while c: path.append(c); c=par[c]
    print("depth",len(path))
    for c in list(reversed(path))[-6:]: print(c)
