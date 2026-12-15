from macro import *
from fz import run, classify
import sys
r=int(sys.argv[1]); ds=[int(x) for x in sys.argv[2].split(',')]
L,s,R=cfg('C',r,ds,'0010')
out,why=run(L+R+'0'*5,len(L),s,int(sys.argv[3]))
for n,(ph,l,rr) in out[:int(sys.argv[4])]: print(n,ph,l[-40:],'|',rr[:50])
