import sys,threading,pickle,time; sys.setrecursionlimit(10**6); threading.stack_size(1<<29); sys.set_int_max_str_digits(0)
exec(open('hc2.py').read().split("def big")[0])
import symmac
_b=symmac.batch
def b2(s):
    res=_b(s)
    if res and res[2]==0: return None
    return res
symmac.batch=b2; cyc.batch=b2
from tower import isH
def big(c): return isH(c) or c>1000
def sh(R): return ' '.join((f'{a}^{"B" if big(b) else b}' if (big(b) or b!=1) else f'{a}') for a,b in R)
def main():
    a,b,c,d=map(int,sys.argv[1:5])
    r,D=12,[[9,1],[5,1],[1,a],[5,1],[1,b],[5,1],[1,c],[3,1],[1,d]]
    for k in range(int(sys.argv[5])):
        t0=time.time()
        ev,res=cyc.cycle(r,D,maxops=10**6,tl=900)
        print('cycle',k,'r',r,round(time.time()-t0),'s',flush=True)
        for x in ev[1:]: print('   ',x[0],x[1],'r',x[2],x[3][:150],flush=True)
        if res[0]!='NEXT':
            s=res[1]; print('  ->',res[0],s[0],s[1],sh(s[2])[:200],s[3],str(s[4])[:200],flush=True); break
        r,D=res[1]
th=threading.Thread(target=main); th.start(); th.join()
