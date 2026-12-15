import sys,threading,random,faulthandler; faulthandler.dump_traceback_later(100,exit=True)
sys.setrecursionlimit(10**6); threading.stack_size(512*1024*1024)
from rltop import top_budget
from msim import cstep
from itertools import groupby
def rl(D): return tuple((d,len(list(g))) for d,g in groupby(D))
def main():
    random.seed(int(sys.argv[1])); bad=0; tot=0
    for it in range(int(sys.argv[2])):
        r=random.choice([3,6,9]); D=[random.choice([0,1,1,1,2,3,5]) for _ in range(random.randint(0,7))]
        if random.random()<0.5: D=D+[1]*random.randint(4,9)+[random.choice([0,2,4])]
        tt=random.randint(0,30000)
        rr,DD=r,list(D); n=0; big=False
        while n<tt:
            c=cstep(rr,DD)
            if c is None: big=True; break
            rr,DD=c; DD=list(DD); n+=1
            if len(DD)>200: break
        if len(DD)>200: continue
        import time; t0=time.time(); a=top_budget(r,rl(D),tt); tot+=1
        if time.time()-t0>2: print("slow",r,D,tt,flush=True)
        if a!=(rr,rl(DD),n,big):
            bad+=1
            if bad<4: print('BAD',r,D,tt,a,(rr,rl(DD),n,big))
    print('tot',tot,'bad',bad,flush=True)
th=threading.Thread(target=main); th.start(); th.join()
