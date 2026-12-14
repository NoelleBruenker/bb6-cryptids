import random
from tform import T as Phi
from trace import step
random.seed(7); bad=0; tot=0; neg=0
for it in range(200000):
    S=[random.choice([0,0,1,1,1,2,3,4,5,6,7,8,9]) for _ in range(random.randint(0,9))]
    r=step(S)
    if r is None:
        if Phi(S)!=0: bad+=1
        continue
    S2,inc=r; tot+=1
    if Phi(S)!=1+Phi(S2): bad+=1
    if Phi(S)<1: neg+=1
print('steps checked',tot,'bad',bad,'nonpositive',neg)
