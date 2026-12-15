import sys,time,threading
import cyc, symmac, sym
cyc.symmac.run_budget=lambda r,R,t,max_ops=None,**k: cyc._rb(r,R,t,max_ops=max_ops,**k)
def main():
    t0=time.time()
    ev,res=cyc.cycle(12,[[9,1],[5,1],[1,2],[5,1],[1,2],[5,1],[1,2],[3,1],[1,2]],maxops=10**6,tl=1700)
    for x in ev: print(x,flush=True)
    print(res[0], res[1][0] if res[0]=='NEXT' else '', cyc.show(res[1][1]) if res[0]=='NEXT' else str(res[1])[:3000], round(time.time()-t0),flush=True)
th=threading.Thread(target=main); th.start(); th.join()
