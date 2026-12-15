from fz import *
from xg import words
import collections
bad=collections.Counter(); good=0
for r,ds in [(6,[1,1]),(6,[1,3]),(12,[1,5,1]),(6,[1,3,5])]:
    t='1'*r+enc(ds)+'01'; out,why=run(t+'0'*10,len(t),'B',int(sys.argv[1]))
    for n,(ph,l,rr) in out:
        if ph=='X':
            if words(rr) is None: bad[(rr[:12],rr[-30:],len(rr))]+=1
            else: good+=1
print('good',good)
for k,v in bad.most_common(15): print(v,k)
