import sys,threading,random
sys.setrecursionlimit(10**6); threading.stack_size(1<<29)
import rlproc
from rlproc import proc,partial,norm
def ref(R,b):
    # reference: disable big-run tricks by expanding? use partial with K large thresholds is same code; instead compare against stepwise peel w/o pextrap
    old=rlproc._pextrap; rlproc._pextrap=lambda *a: None
    rlproc.partial.cache_clear()
    try: return rlproc.partial(R,b)
    finally: rlproc._pextrap=old; rlproc.partial.cache_clear()
def main():
    random.seed(1); bad=0; tot=0
    for it in range(150):
        R=[]
        for _ in range(random.randint(1,4)):
            R.append((random.choice([0,0,1,2,3,4]),random.randint(1,2)))
            if random.random()<0.5: R.append((1,random.randint(65,90)))
        R=norm(tuple(R)); T=proc(R)[0]
        if T<2: continue
        for b in [random.randint(1,min(T-1,10**9)), T-random.randint(1,min(T-1,10**6)), random.randint(1,T-1), (T//7)|1]:
            if not 0<b<T: continue
            r1=ref(R,b); r2=partial(R,b); tot+=1
            if r1!=r2:
                bad+=1
                if bad<4: print('BAD',R,b,r1,r2)
    print('tot',tot,'bad',bad,rlproc.STATS)
th=threading.Thread(target=main); th.start(); th.join()
