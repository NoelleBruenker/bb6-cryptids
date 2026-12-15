from run2 import *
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
t=[i for i,s in enumerate(order) if s[2]==('O',2)][0]
for j,a,b in path(t): print(a,b,'->',show(order[j]))
