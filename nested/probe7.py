import sys,time,pickle; sys.set_int_max_str_digits(0)
from symmac import rule,batch
from sym import step
from tower import isH
def c(n): return (n.desc()[:80] if isH(n) else ('~2^%d'%n.bit_length() if n>10**6 else n))
s=pickle.load(open('q1.pkl','rb')) if False else None
import toploop
r,R=pickle.load(open('toploop.pkl','rb'))
s=('Dp',r,R,('D',),[])
for k in range(24):
    b=batch(s); s=b[1] if b else rule(s)[1]
r,R=s[1],s[2]; t0=time.time(); n=0
while time.time()-t0<80:
    x=step(r,R)
    if x is None: print('BIG'); break
    r,R,t=x; n+=1
    if n in (1,2,3,5,10,100,1000,3000,10000,30000,100000):
        big=[(i,d,c(k)) for i,(d,k) in enumerate(R) if k>10**6]
        print(n,r,len(R),big,flush=True)
