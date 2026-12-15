import sys,collections
sys.argv=[sys.argv[0],sys.argv[1]]
from run7 import *
E=[s for s in order if s[2][2] is None]
tg=collections.Counter((s[4] or 'B').rstrip("'") for s in E)
print(tg.most_common(40))
t=tg.most_common(3)[2][0]
C=[s for s in E if s[0]=='C' and (s[4] or 'B').rstrip("'")==t]
print(t,len(C))
for s in C[:: max(1,len(C)//40)]: print(show(s))
print(G.get(t))
