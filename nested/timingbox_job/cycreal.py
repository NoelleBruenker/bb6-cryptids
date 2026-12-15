import sys,threading,time
from cyc2 import *
from tower import isH
def cnt(c):
    if isH(c):
        e=c.t[0][0]; d=1
        while isH(e): e=e.t[0][0]; d+=1
        return 'T%d(%d)'%(d,e.bit_length() if not isH(e) else -1)
    return str(c) if c<10**6 else 'i%d'%c.bit_length()
def cshow(R): return ' '.join(f'[{d}]^{cnt(c)}' if not (not isH(c) and c==1) else f'[{d}]' for d,c in R)
cyc.show=cshow
def main2():
    r,D=9,[]; ncyc=int(sys.argv[1])
    for k in range(ncyc):
        t0=time.time()
        ev,res=cyc.cycle(r,D,maxops=10**6,tl=10**9)
        print(f'cycle {k}: r {r} {cyc.show(D)}',flush=True)
        for x in ev[1:]: print('   ev',x[0],x[1],'r',x[2],x[3],flush=True)
        if res[0]!='NEXT': print('  ->',res[0],str(res[1])[:600],flush=True); break
        r,D=res[1]; D=[list(x) for x in D]
        print(f'  -> ({round(time.time()-t0)}s, {STAT})',flush=True)
threading.stack_size(1<<30)
th=threading.Thread(target=main2); th.start(); th.join()
