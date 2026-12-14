from s2 import tok
from macro import step, odds_split
import sys
def level(j, ks, maxit=200000):
    st=('C',6*j+6,[2*k+1 for k in ks],'0010'); st=step(st)
    nests=[]
    for it in range(maxit):
        st=step(st)
        if st[0]=='C':
            T=st[3]; isX=T.startswith('0010110')
            nt = None if isX else len(tok(T.rstrip('0')+'0'))
            pre,_=odds_split(st[2])
            if not pre and st[1]>=6 and st[1]%6==0:
                nests.append((it,st[1],len(st[2]),'X' if isX else tok(T.rstrip('0')+'0')[0]))
                return ('NEST-before-pop',it,nests)
            if nt is not None and nt<=2: return ('pop',it,st[1],len(st[2]))
    return ('timeout',)
if __name__=='__main__':
  for j in range(0,4):
    for L in range(0,12):
        ks=[0]+[0]*L+[1]
        print(j,L,level(j,ks)); sys.stdout.flush()
