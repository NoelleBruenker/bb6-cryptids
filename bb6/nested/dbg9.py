import sys,pickle,time,threading; sys.set_int_max_str_digits(0); sys.setrecursionlimit(1000000); threading.stack_size(1<<29)
import sym
from symmac import rule,batch
from tower import isH
def sz(x):
    if isH(x): return 'T[%d terms]'%len(x.t)
    return str(x) if x<10**6 else 'i%d'%x.bit_length()
orig=sym.partial; T0=[time.time()]; cnt=[0]
def wrap(r,R,t,depth=0):
    cnt[0]+=1
    i=len(R)-1
    while i>=0 and R[i][0]%2==1: i-=1
    if depth<40 or cnt[0]%500==0:
        print(round(time.time()-T0[0],1),'#',cnt[0],'depth',depth,'t',sz(t),'runs',len(R),'around',[(d,sz(c)) for d,c in R[max(0,i-3):i+6]],flush=True)
    return orig(r,R,t,depth)
def main():
    s=pickle.load(open('op26.pkl','rb'))
    for k in range(26):
        b=batch(s); s=b[1] if b else rule(s)[1]
    pickle.dump(s,open('op51.pkl','wb'))
    print('ready',s[0],s[3],flush=True)
    sym.partial=wrap; T0[0]=time.time()
    b=batch(s); print('DONE',b[0])
th=threading.Thread(target=main); th.start(); th.join()
