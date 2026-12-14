from suf import proc
import random
random.seed(1); bad=0; n_ok=0
for it in range(300):
    y=random.choice([3,5,7,1001]); n=random.randint(0,4); e=random.randint(1,3); b=random.randint(0,3)
    X=[1]*n+[0]*(2*e)+[1]*b
    got=proc(X,a=y)
    exp=(2**(n+e+1)-1,1,tuple([1]*(n-1)+[2*e+1]+[1]*(2**(n+e)-1+b))) if n>=1 else (2**(e+1)-1,2*e+1,tuple([1]*(2**e-1+b)))
    if got!=exp: bad+=1; print('B',y,n,e,b,got[:2],exp[:2],got[2][:10],exp[2][:10])
    else: n_ok+=1
    X=[1]*n+[0]*(2*e+1)+[1]*b
    got=proc(X,a=y); exp=(2**(e+1)-1,0,tuple([1]*n+[2*e+1]+[1]*(2**e-1+b)))
    if got!=exp: bad+=1; print('A',y,n,e,b,got[:2],exp[:2])
    else: n_ok+=1
print('ok',n_ok,'bad',bad)
