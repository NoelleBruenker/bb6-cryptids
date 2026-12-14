import sys,time,pickle; sys.set_int_max_str_digits(0)
from symmac import rule,batch
from sym import step
def c(n): return n if n<10**6 else 'N%d'%n.bit_length()
r,R=pickle.load(open('toploop.pkl','rb'))
s=('Dp',r,R,('D',),[])
for k in range(24):
    b=batch(s)
    s=b[1] if b else rule(s)[1]
print(s[0],s[1],[(d,c(k)) for d,k in s[2]])
pickle.dump(s,open('q1.pkl','wb'))
r,R=s[1],s[2]; t0=time.time(); n=0
while time.time()-t0<80:
    x=step(r,R)
    if x is None: print('BIG',r,[(d,c(k)) for d,k in R]); break
    r,R,t=x; n+=1
    if n%5000==0: print(n,r,[(d,c(k)) for d,k in R[-12:]],'stepbits',t.bit_length(),flush=True)
