import sys; sys.setrecursionlimit(100000)
import sym
from sym import norm,run_budget
orig=sym.partial
def wrap(r,R,t,depth=0):
    print('depth',depth,'t',t,'bits',bin(t)[2:][:40],'R',[(d,c) for d,c in R])
    return orig(r,R,t,depth)
sym.partial=wrap
sym.PARTIAL_MIN=100
n=30; e=1
R=norm([[5,1],[1,n],[0,2*e],[1,3]])
t=2**(e+2)*(2**20-2**4)+5
A=run_budget(99,R,t)
print('result',A[1])
