import sys; sys.set_int_max_str_digits(0)
from sym import step,norm
from cyc import show
r=3; R=norm([[d,1] for d in [1,0,1]+[0]*5+[1,0,3,0,0,1,4,0,1,1,4,0,1,2,0,2,1,2,0]])
import time; t0=time.time()
for k in range(200000):
    x=step(r,R)
    if x is None: print('bigend',k,r,show(R)); break
    r,R,s=x
    if k<30 or k%5000==0: 
        s=show(R); print(k,r,len(R),s if len(s)<300 else s[:150]+' ... '+s[-150:])
print(time.time()-t0)
