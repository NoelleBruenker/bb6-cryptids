from s2 import tok
from macro import step, odds_split
import itertools, sys
def first_nest(j, ks, maxit=20000):
    st=('C',6*j+6,[2*k+1 for k in ks],'0010')
    st=step(st)
    for it in range(maxit):
        st=step(st)
        if st[0]=='C':
            pre,_=odds_split(st[2])
            if not pre and st[1]>=6 and st[1]%6==0:
                T=st[3]
                front='X' if T.startswith('0010110') else tok(T.rstrip('0')+'0')[0]
                ntk=len(tok(T.rstrip('0')+'0')) if front!='X' else -1
                ds=st[2]
                return (it, st[1], len(ds), ''.join(map(str,ds)) if len(ds)<14 else 'long', front, 'inner' if ntk!=1 else 'outer')
    return 'none<%d'%maxit
if __name__=="__main__":
   for j in range(0,4):
      for pre in itertools.product(range(3),repeat=3):
          ks=list(pre)+[0]*20
          print(j,pre,first_nest(j,ks)); sys.stdout.flush()
