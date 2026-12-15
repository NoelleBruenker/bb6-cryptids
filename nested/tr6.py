import sys,pickle
from sym import step
from tower import isH
import toploop
from symmac import rule,batch
r,R=pickle.load(open('toploop.pkl','rb')); s=('Dp',r,R,('D',),[])
for k in range(24):
    b=batch(s); s=b[1] if b else rule(s)[1]
pickle.dump(s,open('q1.pkl','wb'))
names={}
def c(n):
    if isH(n) or n>10**6:
        return 'B'
    return n
r,R=s[1],s[2]
for n in range(int(sys.argv[1])):
    x=step(r,R); r,R,t=x
    if n>=int(sys.argv[2]): print(n,r,' '.join(f'{d}^{c(k)}' if k!=1 else f'{d}' for d,k in R),'|t',c(t))
