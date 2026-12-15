from s2 import tok
from macro import step, odds_split
from phi import phi
def ntok(T):
    if T.startswith('0010110'): return None
    return len(tok(T.rstrip('0')+'0'))
def run(r,n,fold,maxit=400000):
    base='00'+'10'*fold+'0010'   # F_old then base
    st=('C',r,[1]*n,base)
    n0=2  # tokens of F_old + base
    nests=[]; nonF=0; it=0
    st=step(st); assert st[0]=='Yg'
    for it in range(maxit):
        st=step(st)
        if st[0]=='C':
            T=st[3]; nt=ntok(T)
            pre,ks=odds_split(st[2])
            if not pre:
                front=tok(T.rstrip('0')+'0')[0] if nt else 'X'
                isF = front!='X' and int(front[1:])%3==1
                if st[1]>=6 and st[1]%6==0:
                    nests.append((st[1],tuple(st[2]) if len(st[2])<12 else ('len',len(st[2]),set(st[2])),front))
                if not isF: nonF+=1
            if nt is not None and nt<=2:
                return it, st[1], st[2], phi(st[2]), tok(T.rstrip('0')+'0'), nests, nonF
    return 'timeout', nests[:5], nonF
for r in (18,24):
  for n in range(1,14):
    for fold in (1,4):
      print(r,n,fold, run(r,n,fold))
