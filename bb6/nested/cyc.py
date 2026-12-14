"""run top-level cycles from a top-level N/C9 bigend state (Dp, r, D) until the next top-level bigend; report shapes."""
import sys,time,threading; sys.setrecursionlimit(1000000); threading.stack_size(1<<28)
import symmac
from symmac import rule,batch
_rb=symmac.run_budget
def _rb2(r,R,t,max_ops=None,**k): return _rb(r,R,t,max_ops=min(max_ops or 10**9,150000),**k)
symmac.run_budget=_rb2
from sym import norm
def show(R): return ' '.join(f'[{d}]^{c}' if c!=1 else f'[{d}]' for d,c in R)
def cycle(r,D,maxops=20000,tl=60,verbose=False):
    """D runs at a top-level bigend (Dp, no fuel). returns list of events and next top-level bigend (r,D)."""
    s=('Dp',r,norm([list(x) for x in D]),('D',),[]); ev=[]; ops=0; t0=time.time(); first=True; depth1=False
    while ops<maxops and time.time()-t0<tl:
        ph,rr,R,e,F=s
        try: b=None if first else batch(s)
        except TimeoutError: return ev,('PURE-TIMEOUT',s)
        if b: tag,s2,u=b
        else:
            p=rule(s)
            if p is None: return ev,('NONE',s)
            tag,s2=p
        if tag in ('N','C9'):
            top = (ph=='Dp' and e==('D',) and not F)
            ev.append((tag,'top' if top else 'INNER-from-'+ph,rr,show(R)))
            if not top and tag=='N': return ev,('INNER',s)
            if top and not first: return ev,('NEXT',(rr,R))
        first=False; ops+=1; s=s2
    return ev,('TIMEOUT',s)
if __name__=='__main__':
    def go(r,D):
        ev,res=cycle(r,D)
        print('start r',r,show(norm([list(x) for x in D])))
        for x in ev[1:]: print('   ',x)
        if res[0]=='NEXT': print('  -> next top bigend r',res[1][0],show(res[1][1]))
        else: print('  ->',res[0])
    import itertools
    for a,b,c,d in [(1,2,2,2),(1,2,2,3),(1,2,3,2),(1,3,2,2),(2,2,2,2),(1,2,2,4),(1,2,4,2),(1,4,2,2),(3,2,2,2),(1,2,2,6),(1,2,6,2)]:
            go(12,[[9,1],[5,1],[1,a],[5,1],[1,b],[5,1],[1,c],[3,1],[1,d]])
