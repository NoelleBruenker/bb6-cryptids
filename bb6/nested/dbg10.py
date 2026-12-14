import sys,pickle,time,threading; sys.set_int_max_str_digits(0); sys.setrecursionlimit(1000000); threading.stack_size(1<<29)
import sym
from symmac import rule,batch
from sym import step
from tower import isH
def sz(x):
    if isH(x): return 'T'
    return str(x) if x<10**6 else 'i%d'%x.bit_length()
def show(R): return ' '.join(f'{d if not isH(d) else "H"}^{sz(c)}' for d,c in R)
def main():
    s=pickle.load(open('op26.pkl','rb'))
    for k in range(32):
        b=batch(s); s=b[1] if b else rule(s)[1]
    pickle.dump(s,open('op58.pkl','wb'))
    print('ready',s[0],s[1],show(s[2])[:300],flush=True)
    r,R=s[1],s[2]; t0=time.time(); n=0
    while time.time()-t0<600:
        x=step(r,R)
        if x is None: print('BIG',r,show(R)[:500]); break
        r,R,t=x; n+=1
        if n%20000==0: print(n,r,show(R)[-300:],flush=True)
th=threading.Thread(target=main); th.start(); th.join()
