import sys,time,pickle; sys.set_int_max_str_digits(0)
import re
from symmac import rule,batch
from sym import step,run_budget
from tower import isH
import toploop
def c(n):
    if isH(n): return 'H'
    return n if n<10**6 else 'B%d'%n.bit_length()
r,R=pickle.load(open('toploop.pkl','rb')); s=('Dp',r,R,('D',),[])
t0=time.time()
for k in range(26):
    b=batch(s); s=b[1] if b else rule(s)[1]
print('at op26',s[0],s[1],time.time()-t0,flush=True)
pickle.dump(s,open('op26.pkl','wb'))
for k in range(60):
    t1=time.time()
    b=batch(s)
    if b: tag,s2,u=b
    else: tag,s2=rule(s)
    ph,rr,RR,e,F=s2
    print(k,tag,ph,rr,e,'D',' '.join(f'{d}^{c(x)}' for d,x in RR)[:200],'F',' '.join(f'{t}^{c(x)}' for t,x in F)[:150],round(time.time()-t1,2),flush=True)
    s=s2
