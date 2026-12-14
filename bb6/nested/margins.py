import sys,time,pickle,threading; sys.set_int_max_str_digits(0); sys.setrecursionlimit(1000000); threading.stack_size(1<<29)
import sym
from symmac import rule,batch
from sym import run_budget,norm,flog2
from tower import isH
def sz(x):
    if isH(x):
        e,c=x.t[0]; return 'T(2^%s)'%sz(e)
    return str(x) if x<10**6 else 'i%d'%x.bit_length()
def show(R): return ' '.join(f'[{d if not isH(d) else "H"}]^{sz(c)}' for d,c in R)
def ratio(T,W2):
    # report log2(T) - log2(W2) roughly, and exact sign of T-W2
    try: return f'log2 ratio ~ {flog2(T)-flog2(W2)}' if not (isH(flog2(T)-flog2(W2))) else 'huge'
    except Exception as ex: return 'n/a'
def main():
    s=('Dp',3,[[0,1]],('D',),[]); ev=0; t0=time.time(); ops=0
    while time.time()-t0<float(sys.argv[1]):
        ph,r,R,e,F=s
        # margin check before X-runs
        if ph=='X' and e==('X',0) and F and F[0][0]==2 and F[0][1]>=2:
            c=F[0][1]-1
            try:
                r2,R2,T,big,_=run_budget(r,R,None,max_ops=300000)
                print(f'  XRUN words={sz(c)} T={sz(T)} T>2c={T>2*c} {ratio(T,2*c)} D={show(R)[:160]}',flush=True)
            except TimeoutError: print('  XRUN T: timeout',flush=True)
        try: b=batch(s)
        except TimeoutError: print('batch timeout at',ph,r); break
        if b: tag,s2,u=b
        else:
            p=rule(s)
            if p is None: print('NONE'); break
            tag,s2=p
        ops+=1
        if tag in('N','C9','YE','Q1','YLEFT'):
            print(f'op {ops} {tag} from {ph} r={r} D={show(R)[:300]}',flush=True)
        s=s2
th=threading.Thread(target=main); th.start(); th.join()
