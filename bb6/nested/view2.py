from tok import *
import sys
r=int(sys.argv[1]); ds=list(map(int,sys.argv[2].split(','))) if sys.argv[2] else []; a=int(sys.argv[3]); b=int(sys.argv[4]); every=int(sys.argv[5])
t=build(r,ds); m=TM(t,len(t),1)
while m.n<b:
    if m.n>=a and (m.n-a)%every==0: print(m.n, snap(m))
    if not m.step(): print("HALT",m.n); break
