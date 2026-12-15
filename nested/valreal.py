import sys
from collections import Counter
from tm import TM
from ms import macro_run
from msim import rule
def canon(S):
    if isinstance(S,str): return S
    ph,r,D,pre,F=S; return (ph,r,tuple(D),(pre+''.join('00'+'10'*m for m in F)).rstrip('0'))
N=int(sys.argv[1]); prev=[None]; st=Counter(); ex={}
def cb(n,s):
    A=prev[0]; B=(s[0],s[1],s[2],s[4],s[5]); prev[0]=B
    if A is None: print('first',n,B); return
    p=rule(A)
    if p is None: st['none',A[0]]+=1; ex.setdefault(('none',A[0]),(n,A,B))
    elif canon(p[1])!=canon(B): st['bad',p[0]]+=1; ex.setdefault(('bad',p[0]),(n,A,B,p[1]))
    else: st['ok']+=1
m=TM([],0,0)
out=macro_run(0,[],N,tape=m,cb=cb)
print(dict(st),'last',prev[0] and (prev[0][0],prev[0][1],len(prev[0][2]),prev[0][3][:10],prev[0][4][:10]), 'steps',m.n)
for k,v in ex.items(): print(k,str(v)[:600])
