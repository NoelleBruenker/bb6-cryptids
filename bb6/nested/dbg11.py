import sys,pickle,time; sys.set_int_max_str_digits(0)
import sym
from sym import step,_chain_jump,norm
from tower import isH
def sz(x):
    if isH(x): return 'T'
    return str(x) if x<10**6 else 'i%d'%x.bit_length()
def show(R): return ' '.join(f'{d if not isH(d) else "H"}^{sz(c)}' for d,c in R)
s=pickle.load(open('op58.pkl','rb'))
r,R=s[1],s[2]; seen={}; used=0; st=[]; n=0; t0=time.time()
while time.time()-t0<1200:
    x=step(r,R)
    if x is None: print('BIG',r,show(R)[:500]); break
    r,R,u=x; used+=u; n+=1
    jr=_chain_jump(seen,r,R,used,None,st)
    if jr: R,used=jr; seen.clear(); print('JUMP',st[-1],n,show(R)[-200:],flush=True)
    if n%20000==0: print(n,r,len(seen),show(R)[-250:],flush=True)
