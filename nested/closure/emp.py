from macro import *
from fz import run
for r in (6,12,18):
  for T in ('0010','001010','0010110101010'+'0010'):
    L,s,R=cfg('C',r,[],T)
    out,why=run(L+R+'0'*8,len(L),s,3000)
    print(r,T,why,[ (n,ph,l[-20:],rr[:20]) for n,(ph,l,rr) in out[:3]])
