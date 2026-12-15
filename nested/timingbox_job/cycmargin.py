import sys
sys.argv=[sys.argv[0]]+sys.argv[1:]
import cyc2, rltop
from sym import flog2
from tower import isH
_orig=cyc2.rb
LOG=[]
def rb2(r,R,t,max_ops=None,**k):
    res=_orig(r,R,t,max_ops=max_ops,**k)
    if t is not None and not isH(t) and t<1000: return res
    if t is not None:
        try:
            r2,D2,T=rltop.top_pure(r,tuple((d,c) for d,c in R),maxit=10**5)
            d=flog2(T)-flog2(t)
            ds=str(d) if not isH(d) else 'tower('+d.desc()[:40]+')'
            print('   MARGIN budget~2^%s overflow-at~2^%s  log2(T/t)~%s  overflowed=%s'%(
                (lambda x: x if not isH(x) else 'H')(flog2(t)) if not isH(t) else 'H', 'H' if isH(T) else flog2(T), ds, res[3]),flush=True)
        except Exception as e: print('   MARGIN err',repr(e)[:100],flush=True)
    return res
cyc2.symmac.run_budget=rb2; cyc2.cyc.symmac.run_budget=rb2
exec(open('cycreal.py').read().replace('from cyc2 import *','from cyc2 import *\nimport cyc2 as _c2\ncyc.symmac.run_budget=rb2'))
