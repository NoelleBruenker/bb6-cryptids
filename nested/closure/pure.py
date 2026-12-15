from macro import odds_split, stepD, rawD
def cstep(r,ds):
    pre,ks=odds_split(ds)
    if pre:
        b=pre[-1]; Y=pre[:-1]
        if Y:
            a=Y[-1]; Y=Y[:-1]
            if b==0: return r,stepD(Y,a+1,ks)
            i=(b-2)//2; return r,stepD(Y+[a+1]+[0]*(2*i+1),0,ks)
        if b==0: return r+6,rawD(ks)
        i=(b-2)//2; return r+3,stepD([0]*(2*i+1),0,ks)
    return None
def N(r,ds,cap=10**6):
    n=0
    while True:
        if ds and all(d%2 for d in ds): return n,r,ds
        x=cstep(r,ds)
        if x is None: return n,r,ds
        r,ds=x; n+=1
        if n>cap: return None
for m in range(1,16,2):
    print('0^%d'%m, N(3,[0]*m)[:2])
# after carry3: digits stepD(0^(2k+2),0,ks)
import itertools
for k in range(0,3):
    for ks in ([],[0],[0,0],[1],[0,1]):
        ds=stepD([0]*(2*k+2),0,ks)
        print('carry3 k',k,'ks',ks, N(3,ds)[:2])
for j in range(0,3):
    for ks in ([],[0],[0,0],[1]):
        ds=stepD([0]*(2*j+3),0,ks); print('carry9 j',j,'ks',ks,N(3,ds)[:2])
