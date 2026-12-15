from macro import *
from fz import run
for T in ('010','0100010','010101010'):
    L,s,R=cfg('Aw',3,[0,3,1,1],T)
    out,why=run(L+R+'0'*8,len(L),s,2000)
    print(T,why,[(n,ph,l[-16:],rr[:20]) for n,(ph,l,rr) in out[:3]])
