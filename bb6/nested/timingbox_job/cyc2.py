import sys,time,threading; sys.setrecursionlimit(1000000); threading.stack_size(1<<29); sys.set_int_max_str_digits(0)
import symmac, rltop
from tower import H
_rb=symmac.run_budget
STAT={'rl':0}
def rb(r,R,t,max_ops=None,**k):
    if t is None and all(not isinstance(d,H) for d,c in R):
        try: return _rb(r,R,t,max_ops=20000,**k)
        except TimeoutError: pass
        r2,D2,T=rltop.top_pure(r,tuple((d,c) for d,c in R),maxit=10**5)
        STAT['rl']+=1
        return r2,[list(x) for x in D2],T,True,1
    try: return _rb(r,R,t,max_ops=min(max_ops or 10**9,20000),**k)
    except TimeoutError:
        if any(isinstance(d,H) for d,c in R) or k.get('first_plain'): raise
        r2,D2,u,big=rltop.top_budget(r,tuple((d,c) for d,c in R),t,maxit=10**5)
        STAT['rlb']=STAT.get('rlb',0)+1
        return r2,[list(x) for x in D2],u,big,1
symmac.run_budget=rb
import cyc
cyc.symmac.run_budget=rb
def go(r,D,tl=100):
    ev,res=cyc.cycle(r,D,maxops=10**6,tl=tl)
    print('start r',r,cyc.show(D),flush=True)
    for x in ev[1:]: print('   ',x[0],x[1],'r',x[2],x[3][:300],flush=True)
    if res[0]=='NEXT': print('  -> next top bigend r',res[1][0],cyc.show(res[1][1])[:400],flush=True)
    else: print('  ->',res[0],str(res[1])[:400],flush=True)
    print('  rl calls',STAT,flush=True)
def main():
    a,b,c,d=map(int,sys.argv[1:5])
    go(12,[[9,1],[5,1],[1,a],[5,1],[1,b],[5,1],[1,c],[3,1],[1,d]])
th=threading.Thread(target=main); th.start(); th.join()
