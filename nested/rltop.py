import sys
from rlproc import proc,U,norm,popfirst
def top_pure(r,D,maxit=10**6,verbose=False):
    D=norm(D); T=0; it=0
    while it<maxit:
        it+=1
        if not D:
            if r==3: D=((0,2),); T+=1; continue
            return r,D,T
        x,Sp=popfirst(D)
        t1,i1,S1=proc(Sp); T+=t1; x2=x+i1
        if x2%2:
            D=norm(((x2,1),)+S1)
            if r!=3: return r,D,T
            D=norm(((0,2),)+U(D)); T+=1; ev='carry'
        elif x2==0: D=U(S1); r+=6; T+=1; ev='raw6'
        else: D=norm(((0,x2-1),(1,1))+U(S1)); r+=3; T+=1; ev='raw3'
        if verbose and (it<60 or it%verbose==0): print(it,ev,r,len(D),show(D)[:300],'T~2^'+str(T.bit_length())[:60],flush=True)
    raise TimeoutError
def show(R): return ' '.join(f'[{d}]^{c}' if c!=1 else f'[{d}]' for d,c in R)
if __name__=='__main__':
    import threading,random
    sys.setrecursionlimit(10**6); threading.stack_size(512*1024*1024)
    def main():
        from msim import cstep
        from itertools import groupby
        random.seed(1); bad=0; tot=0
        for it in range(300):
            r=random.choice([3,6,9]); D=[random.choice([0,1,1,2,3,5]) for _ in range(random.randint(0,6))]
            rr,DD=r,list(D); n=0
            while n<20000:
                c=cstep(rr,DD)
                if c is None: break
                rr,DD=c; DD=list(DD); n+=1
            if n>=20000: continue
            a=top_pure(r,tuple((d,len(list(g))) for d,g in groupby(D))); tot+=1
            if (a[0],a[1],a[2])!=(rr,tuple((d,len(list(g))) for d,g in groupby(DD)),n):
                bad+=1
                if bad<4: print('BAD',r,D,a,(rr,DD,n))
        print('tot',tot,'bad',bad)
    th=threading.Thread(target=main); th.start(); th.join()

def top_budget(r,D,t,maxit=10**6):
    """cstep semantics: run exactly t steps or until bigend. returns (r,D,used,bigend)"""
    from rlproc import partial
    D=norm(D); T=0; it=0
    while it<maxit:
        it+=1
        if T==t: return r,D,T,False
        if not D:
            if r==3: D=((0,2),); T+=1; continue
            return r,D,T,True
        x,Sp=popfirst(D)
        t1,i1,S1=proc(Sp)
        if T+t1>=t:
            if T+t1==t: return r,norm(((x+i1,1),)+S1),t,False
            st,i=partial(Sp,t-T); return r,norm(((x+i,1),)+st),t,False
        T+=t1; x2=x+i1
        if x2%2:
            D=norm(((x2,1),)+S1)
            if r!=3: return r,D,T,True
            D=norm(((0,2),)+U(D)); T+=1
        elif x2==0: D=U(S1); r+=6; T+=1
        else: D=norm(((0,x2-1),(1,1))+U(S1)); r+=3; T+=1
    raise TimeoutError
