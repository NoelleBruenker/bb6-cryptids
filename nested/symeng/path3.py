import sys
sys.argv=[sys.argv[0]]+sys.argv[1:2]
from run4 import *
par={}
for i,e in edges.items():
    if e[0]!='fail':
        for j in e[-1]: par.setdefault(j,(i,e[0],e[1]))
def path(j):
    out=[]
    while j in par:
        i,a,b=par[j]; out.append((j,a,b)); j=i
    out.append((j,'start',''))
    return out[::-1]
import builtins
t=nodes[fails[int(sys.argv[2]) if len(sys.argv)>2 else 0][0]]
for j,a,b in path(t): print(a,b,'->',show(order[j]))
