import sys,time,threading,pickle; sys.setrecursionlimit(1000000); threading.stack_size(1<<29); sys.set_int_max_str_digits(0)
import symmac, rltop
from tower import H, isH
_rb=symmac.run_budget
def rb(r,R,t,max_ops=None,**k):
    if t is None and all(not isinstance(d,H) for d,c in R):
        try: return _rb(r,R,t,max_ops=20000,**k)
        except TimeoutError: pass
        r2,D2,T=rltop.top_pure(r,tuple((d,c) for d,c in R),maxit=10**5)
        return r2,[list(x) for x in D2],T,True,1
    try: return _rb(r,R,t,max_ops=min(max_ops or 10**9,20000),**k)
    except TimeoutError:
        if any(isinstance(d,H) for d,c in R) or k.get('first_plain'): raise
        r2,D2,u,big=rltop.top_budget(r,tuple((d,c) for d,c in R),t,maxit=10**5)
        return r2,[list(x) for x in D2],u,big,1
symmac.run_budget=rb
import cyc
cyc.symmac.run_budget=rb
def big(c): return isH(c) or c>1000
def sh(R): return ' '.join((f'{a}^{"B" if big(b) else b}' if (big(b) or b!=1) else f'{a}') for a,b in R)
def off(R): # offsets of big blocks relative to unperturbed are printed raw-ish
    return [ (b if not isH(b) else 'H') for a,b in R if big(b)]
def run(r,D,n,tag):
    out=[]
    for k in range(n):
        ev,res=cyc.cycle(r,D,maxops=10**6,tl=400)
        if res[0]!='NEXT': out.append(res[0]); break
        r,D=res[1]; out.append((r,sh(D)))
    return out,(r,D)
DMS=[2**j for j in range(1,40,3)]+[3*2**20,5*2**24]
def main():
    a,b,c,d=map(int,sys.argv[1:5]); K=int(sys.argv[5]); N=int(sys.argv[6])
    r,D=12,[[9,1],[5,1],[1,a],[5,1],[1,b],[5,1],[1,c],[3,1],[1,d]]
    _,(r,D)=run(r,D,K,'pre')
    print('base r',r,sh(D),flush=True)
    idx=[i for i,(x,y) in enumerate(D) if big(y)]
    for pert in [None]+[(i,dm) for i in idx[:1] for dm in DMS]:
        DD=[list(x) for x in D]
        if pert: DD[pert[0]][1]=DD[pert[0]][1]+pert[1]
        t0=time.time(); out,_=run(r,DD,N,pert)
        if pert is None: base_out=out
        else: print("   SAME" if out==base_out else "   DIFF")
        print('pert',pert,round(time.time()-t0),'s',flush=True)
        for o in out: print('    ',o,flush=True)
th=threading.Thread(target=main); th.start(); th.join()
