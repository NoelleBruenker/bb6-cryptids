import sys,threading,random,time
sys.setrecursionlimit(10**6); threading.stack_size(512*1024*1024)
import rlproc
from functools import lru_cache
from memo import U
from itertools import groupby
class Big(Exception): pass
@lru_cache(maxsize=None)
def mproc(S):
    if len(S)>1500: raise Big
    if all(d%2 for d in S): return (0,0,S)
    x,Sp=S[0],S[1:]
    t1,i1,S1=mproc(Sp); x2=x+i1
    if x2%2: return (t1,0,(x2,)+S1)
    if x2==0: inc=2; S2=U(S1)
    else: inc=1; S2=(0,)*(x2-1)+(1,)+U(S1)
    t3,i3,S3=mproc(S2)
    return (t1+1+t3, inc+i3, S3)
def rl(S): return tuple((d,len(list(g))) for d,g in groupby(S))
def main():
    random.seed(int(sys.argv[1])); bad=0; tot=0; skip=0; t0=time.time()
    while time.time()-t0<70:
        n=random.randint(1,5); S=[]
        for _ in range(n):
            if random.random()<0.4: S+=[1]*random.randint(8,11)
            else: S+=[random.choice([0,0,1,2,3,4,5])]*random.randint(1,2)
        S=tuple(S)
        try: a=mproc(S)
        except Big: skip+=1; continue
        b=rlproc.proc(rl(S)); tot+=1
        if (a[0],a[1],rl(a[2]))!=b:
            bad+=1
            if bad<5: print('BAD',rl(S),'memo',a[0],a[1],rl(a[2])[:8],'rl',b[0],b[1],b[2][:8])
    print('tot',tot,'bad',bad,'skip',skip,rlproc.STATS,flush=True)
th=threading.Thread(target=main); th.start(); th.join()
