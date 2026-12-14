"""Conjectured exact recursion for proc(S) = (T, inc, final) with no re-processing (re-entry lemma)."""
import sys
def aval(F):
    """a(F) = 2^(sum k) over digits 2k+1 of all-odd F; None if F all ones"""
    if all(d==1 for d in F): return None
    L=list(F)
    while L[-1]==1: L.pop()
    K=(L[-1]-1)//2+sum((d-1)//2+1 for d in L[:-1])
    return 2**K
def fproc(S):
    if not S: return (0,0,())
    x=S[0]; t1,i1,S1=fproc(S[1:])
    x2=x+i1
    if x2%2: return (t1,0,(x2,)+S1)
    a=aval(S1)
    if x2==0:
        if a is None: return (t1+1,2,S1)
        d=S1[0]; Fp=S1[1:]
        return (t1+2*a, 2+d, Fp+(1,)*a)
    j=(x2-2)//2
    if a is None:
        p=len(S1)
        if j==0: return (t1+2,3,(1,)*(p+1))
        return (t1+1+2**(j+1)-1, 1, (2*j+1,)+(1,)*(p+1+2**j-1))
    return (t1+2**(j+2)*a, 1, (2*j+1,)+S1+(1,)*(2**(j+1)*a))
if __name__=='__main__':
    import threading,random
    sys.setrecursionlimit(10**6); threading.stack_size(1<<28)
    def main():
        from memo import proc
        random.seed(int(sys.argv[1])); bad=0; tot=0
        for it in range(3000):
            S=tuple(random.choice([0,0,1,1,1,2,3,4,5,6]) for _ in range(random.randint(0,6)))
            f=fproc(S)
            if f[0]>20000 or len(f[2])>3000: continue
            p=proc(S); tot+=1
            if p!=f:
                bad+=1
                if bad<6: print('BAD',S,'proc',p[0],p[1],p[2][:12],'fast',f[0],f[1],f[2][:12])
        print('tot',tot,'bad',bad)
    th=threading.Thread(target=main); th.start(); th.join()
