from macro import *
from fz import run
for R in ('0110'+'0010','0110101010'+'0010','0110'+'001010'+'0010'):
    L,s,RR=cfg('Yg',3,[1,1,2],R)
    out,why=run(L+RR+'0'*8,len(L),s,3000)
    print(R,why,[(n,ph,l[-14:],rr[:24]) for n,(ph,l,rr) in out[:4]])
