import sys
sys.argv=[sys.argv[0],sys.argv[1]]
from run6h import *
par={}
for i,e in edges.items():
    if e[0]!='fail':
        for j in e[-1]: par.setdefault(j,(i,e[0],e[1]))
def path(j):
    out=[]
    while j in par:
        i,a,b=par[j]; out.append((j,a,b)); j=i
        if len(out)>80: break
    out.append((j,'start',''))
    return out[::-1]
def bits(s):
    return ''.join(''.join(map(str,g[1])) if g[0]=='L' else ''.join(map(str,g[2]))*2 for g in s[3])
t=[i for i,s in enumerate(order) if '0011' in bits(s)[:12] and s[0]=='PC'][0]
for j,a,b in path(t)[-30:]: print(a,b,'->',show(order[j]))
