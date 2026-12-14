import time,sys,pickle
from sym import step,norm
from tower import isH
import toploop
from symmac import rule,batch
r,R=pickle.load(open('toploop.pkl','rb')); s=('Dp',r,R,('D',),[])
for k in range(24):
    b=batch(s); s=b[1] if b else rule(s)[1]
print([(d,c if c<10**6 else 'N') for d,c in s[2]])
N=s[2][-1][1]; print('N bits',N.bit_length(),'N mod 8',N%8)
for K in [30,300,2686]:
  for NN in [N, 2**2702]:
    R=[list(x) for x in s[2]]; R[8]=[1,K]; R[-1]=[1,NN]; r=3; n=0; t0=time.time()
    while n<60000:
        x=step(r,R)
        if x is None: break
        r,R,_=x; n+=1
    print('K',K,'N same' if NN==N else '2^2702','ops',n,round(time.time()-t0,1),flush=True)
