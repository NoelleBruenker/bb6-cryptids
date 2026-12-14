import sys,threading,time
from cyc2 import *
def main2():
    a,b,c,d=map(int,sys.argv[1:5]); ncyc=int(sys.argv[5])
    r,D=12,[[9,1],[5,1],[1,a],[5,1],[1,b],[5,1],[1,c],[3,1],[1,d]]
    for k in range(ncyc):
        t0=time.time()
        ev,res=cyc.cycle(r,D,maxops=10**6,tl=600)
        inner=[x for x in ev[1:] if x[1]!='top']
        print(f'cycle {k}: r {r} {cyc.show(D)[:200]}',flush=True)
        for x in ev[1:]: print('   ev',x[0],x[1],'r',x[2],x[3][:200],flush=True)
        if res[0]!='NEXT': print('  ->',res[0],str(res[1])[:600],flush=True); break
        r,D=res[1]; D=[list(x) for x in D]
        print(f'  -> r {r} {cyc.show(D)[:300]}  ({round(time.time()-t0)}s, rl {STAT})',flush=True)
th=threading.Thread(target=main2); th.start(); th.join()
