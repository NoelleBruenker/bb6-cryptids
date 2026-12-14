import sys,time,pickle; sys.set_int_max_str_digits(0)
from symmac import rule,batch
from sym import run_budget
from tower import isH
s=pickle.load(open('op26.pkl','rb'))
for k in range(26):
    b=batch(s) if k!=25 else None
    s=b[1] if b else rule(s)[1]
pickle.dump(s,open('op52.pkl','wb'))
ph,r,R,e,F=s
print(ph,r,e,F[0][0], 'words', F[0][1].desc()[:200] if isH(F[0][1]) else F[0][1])
t0=time.time()
try:
    r2,R2,u,big,ops=run_budget(r,R,None,max_ops=400000)
    print('T to bigend:', u.desc()[:300] if isH(u) else u.bit_length(), 'r2',r2,'ops',ops, time.time()-t0)
    W=F[0][1]
    print('budget 2*words vs T:  T < 2W ?', u < 2*W)
except TimeoutError as ex: print('timeout', str(ex)[:500])
def sz(x): return ('H:'+x.desc()[:150]) if isH(x) else 'int bits %d'%x.bit_length()
print('T',sz(u)); print('W',sz(W))
def top(x,d=0):
    if not isH(x): return 'int(%d bits)'%x.bit_length()
    e,c=x.t[0]
    return f'{c.bit_length()}bitcoef*2^({top(e,d+1)}) [{len(x.t)} terms]'
print('T~',top(u)); print('W~',top(W)); print('T-2W~', top(u-2*W))
