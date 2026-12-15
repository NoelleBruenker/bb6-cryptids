from fz import *
from xg import words
t='1'*6+enc([1,1])+'01'; out,why=run(t+'0'*10,len(t),'B',60000)
prev=None
for i,(n,(ph,l,rr)) in enumerate(out):
    if ph=='X' and words(rr) is None:
        for m,(p2,l2,r2) in out[max(0,i-3):i+3]: print(m,p2,l2[-25:],'|',r2[:50])
        print('--')
        break
