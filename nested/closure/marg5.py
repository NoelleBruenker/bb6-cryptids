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
LOG=[]
_batch=symmac.batch
def batch2(s):
    ph,r,R,e,F=s
    res=_batch(s)
    if res and res[0]=='PURE':
        LOG.append(dict(kind='PURE',r=r,R=[tuple(x) for x in R],out=res[1][2],r2=res[1][1],u=res[2]))
        print('PURE r',r,'->',res[1][1],'R',[tuple(x) for x in R][:20],flush=True)
    if res and res[0]=='XRUN':
        c=F[0][1]-1
        if isH(c) or c>=20:
            try: T=rltop.top_pure(r,tuple((d,cc) for d,cc in R),maxit=10**5)[2]
            except Exception as ex: T=None
            LOG.append(dict(kind='XRUN',r=r,R=[tuple(x) for x in R],c=c,F=[tuple(x) for x in F[:8]],u=res[2],T=T))
            print('XRUN r',r,'c',c if not isH(c) else 'H','R',[tuple(x) for x in R][:12],'T',T if not isH(T) else 'H',flush=True)
    return res
symmac.batch=batch2
import cyc
cyc.symmac.run_budget=rb; cyc.batch=batch2
def go(r,D,ncyc=4,tl=200):
    for k in range(ncyc):
        print('CYCLE',k,'r',r,cyc.show(D)[:300],flush=True)
        ev,res=cyc.cycle(r,D,maxops=10**6,tl=tl)
        for x in ev[1:]: print('   ',x[0],x[1],'r',x[2],x[3][:200],flush=True)
        if res[0]!='NEXT': print('  ->',res[0]); break
        r,D=res[1]
        pickle.dump(LOG,open(OUT,'wb'))
OUT=None
def main():
    global OUT; OUT='margX_%s.pkl'%'_'.join(sys.argv[1:5])
    a,b,c,d=map(int,sys.argv[1:5])
    go(12,[[9,1],[5,1],[1,a],[5,1],[1,b],[5,1],[1,c],[3,1],[1,d]],ncyc=int(sys.argv[5]) if len(sys.argv)>5 else 3)
    pickle.dump(LOG,open(OUT,'wb'))
th=threading.Thread(target=main); th.start(); th.join()
