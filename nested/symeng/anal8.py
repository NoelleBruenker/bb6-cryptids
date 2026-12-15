import sys,collections
sys.argv=[sys.argv[0],sys.argv[1]]
from run6 import *
E=[(i,s) for i,s in enumerate(order) if s[2][0]=='E' and s[0]=='C' and edges.get(i,('?',))[0]!='exit']
print(len(E),'non-exit E C states')
why=collections.Counter()
for i,s in E:
    k,r,dig,segs,tail=s
    w=[]
    if dig[3]<3: w.append('m<3')
    if tail not in (None,'S','KW',"KW'"): w.append('tail '+tail)
    if not s1_legal(segs): w.append('notS1')
    why[tuple(w)]+=1
print(why)
print(collections.Counter(s[2][3] for i,s in E))
for i,s in E[-20:]: print(show(s), edges.get(i))
