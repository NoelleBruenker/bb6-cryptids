import sys,threading,pickle; sys.setrecursionlimit(10**6); threading.stack_size(1<<29); sys.set_int_max_str_digits(0)
exec(open('hc2.py').read().split("def big")[0])
from symmac import rule,batch
from tower import isH
def big(c): return isH(c) or c>1000
def sh(R): return ' '.join((f'{a}^{"B" if big(b) else b}' if (big(b) or b!=1) else f'{a}') for a,b in R)
def main():
    r,D=12,[[9,1],[5,1],[1,1],[5,1],[1,2],[5,1],[1,2],[3,1],[1,2]]
    for k in range(2):
        ev,res=cyc.cycle(r,D,maxops=10**6,tl=400); r,D=res[1]
    # now at cycle 2 start: trace each op
    s=('Dp',r,[list(x) for x in D],('D',),[]); first=True
    for it in range(200):
        ph,rr,R,e,F=s
        b=None if first else batch(s)
        if b: tag,s2,u=b
        else: tag,s2=rule(s); u=1
        Fs=[(a,(b if not isH(b) else 'H['+str(b)[-14:])) for a,b in F[:3]]
        print(it,tag,ph,rr,e,'|R|',len(R),'tail',sh(R[-3:]),'F',Fs,'u',('H' if isH(u) else u),flush=True)
        first=False; s=s2
        if tag=='XRUN' and isH(F[0][1]): break
th=threading.Thread(target=main); th.start(); th.join()
