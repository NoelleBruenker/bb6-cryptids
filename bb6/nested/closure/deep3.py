import sys,threading,pickle,time; sys.setrecursionlimit(10**6); threading.stack_size(1<<29); sys.set_int_max_str_digits(0)
exec(open('hc2.py').read().split("def big")[0])
import symmac, rltop, zext
from symmac import rule
from tower import isH
from cong1 import m2
def rb3(r,R,t,max_ops=None,**k):
    try: return _rb(r,R,t,max_ops=min(max_ops or 10**9,20000),**k)
    except TimeoutError:
        if k.get('first_plain'): raise
        if t is None:
            r2,D2,T=rltop.top_pure(r,tuple((d,c) for d,c in R),maxit=10**5); return r2,[list(x) for x in D2],T,True,1
        r2,D2,u,bg=rltop.top_budget(r,tuple((d,c) for d,c in R),t,maxit=10**5); return r2,[list(x) for x in D2],u,bg,1
symmac.run_budget=rb3
_b=symmac.batch
LOG=[]
def b2(s):
    res=_b(s)
    if res and res[2]==0: return None
    if res and res[0]=='XRUN':
        ph,r,R,e,F=s; c=F[0][1]-1
        if isH(c) or c>10**5:
            try: T=rltop.top_pure(r,tuple((d,cc) for d,cc in R),maxit=10**5)[2]
            except Exception as ex: T=None
            if T is not None:
                diff=T-2*c; small=(not isH(diff)) and abs(diff)<100
                LOG.append(dict(r=r,R=[tuple(x) for x in R],F=[tuple(x) for x in F[:6]],c=c,T=T,res=m2(diff,8),full=res[2]==2*c)); pickle.dump(LOG,open('deep3.pkl','wb'))
                print('XRUN r',r,'towerc',isH(c),'diff mod256',m2(diff,8),'SMALL' if small else '','full' if res[2]==2*c else 'OVF',flush=True)
    return res
symmac.batch=b2
def main():
    a,b,c,d=map(int,sys.argv[1:5])
    r,D=12,[[9,1],[5,1],[1,a],[5,1],[1,b],[5,1],[1,c],[3,1],[1,d]]
    s=('Dp',r,[list(x) for x in D],('D',),[]); first=True; t0=time.time(); ops=0
    while time.time()-t0<float(sys.argv[5]):
        bb=None if first else b2(s)
        if bb: tag,s2,u=bb
        else:
            p=rule(s)
            if p is None: print('NONE',s[0],s[1]); break
            tag,s2=p
        if tag in ('N','C9'):
            ph,rr,R,e,F=s; top=(ph=='Dp' and e==('D',) and not F)
            print('EV',tag,'top' if top else 'inner-from-'+ph,'r',rr,'|R|',len(R),'|F|',len(F),round(time.time()-t0),flush=True)
        first=False; s=s2; ops+=1
    print('ops',ops)
th=threading.Thread(target=main); th.start(); th.join()
