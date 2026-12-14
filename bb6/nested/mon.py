import sys,time; sys.set_int_max_str_digits(0)
from sym import step
def c(n): return n if n<10**6 else 'N%d'%n.bit_length()
R=[[0,1],[5,1],[0,1],[3,1],[0,2],[2,1],[1,4],[0,4],[1,2686],[0,1],[2,1],[1,2**2702+12345]]
r=3; t0=time.time(); n=0
while time.time()-t0<90:
    x=step(r,R)
    if x is None: print('BIG',r,[(d,c(k)) for d,k in R]); break
    r,R,t=x; n+=1
    if False: print(n,r,len(R),[(d,c(k)) for d,k in R[-14:]],flush=True)
