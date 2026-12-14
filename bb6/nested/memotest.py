import sys,random,threading,time
sys.setrecursionlimit(10**6); threading.stack_size(512*1024*1024)
from memo import top_pure, proc
from msim import cstep
def main():
    random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 1); bad=0; tot=0; t0=time.time()
    for it in range(int(sys.argv[2]) if len(sys.argv)>2 else 60):
        r=random.choice([3,6,9]); D=[random.choice([0,1,1,2,3,5]) for _ in range(random.randint(0,6))]
        rr,DD=r,list(D); n=0
        while n<20000:
            c=cstep(rr,DD)
            if c is None: break
            rr,DD=c; DD=list(DD); n+=1
        if n>=20000: continue
        a=top_pure(r,D); tot+=1
        if (a[0],list(a[1]),a[2])!=(rr,DD,n):
            bad+=1
            if bad<5: print('BAD',r,D,a,(rr,DD,n))
    print('tot',tot,'bad',bad,'cache',proc.cache_info().currsize,'t',round(time.time()-t0,1),flush=True)
th=threading.Thread(target=main); th.start(); th.join()
