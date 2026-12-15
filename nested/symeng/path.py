import sys
from run1 import *
par={}
for i,e in edges.items():
    if e[0]!='fail':
        for j in e[-1]: par.setdefault(j,(i,e[0],e[1]))
def path(j):
    out=[]
    while j in par and j!=0:
        i,a,b=par[j]; out.append((j,a,b)); j=i
    return out[::-1]
tgt=[nodes[s] for s,r in fails]+[i for i,s in enumerate(order) if s[2]==('O',2)][:1]
for t in tgt[:2]:
    print('----')
    for j,a,b in path(t): print(a,b,'->',show(order[j]))
