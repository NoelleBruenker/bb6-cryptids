from s2 import tok
from macro import step
from phi import phi
import itertools
def frame(j,ks,maxit=200000):
    st=('C',6*j+6,[2*k+1 for k in ks],'0010')
    nx=step(st); assert nx[0]=='Yg', nx
    st=nx
    for it in range(maxit):
        st=step(st)
        if st[0]=='C':
            tk=tok(st[3].rstrip('0')+'0') if not st[3].startswith('0010110') else None
            if tk is not None and len(tk)==2 and tk[1]=='W1':
                return it, st[1], st[2], phi(st[2]), tk
            if tk is not None and len(tk)==1: return it,'base-front',st[2],phi(st[2]),tk
    return None
for j in range(0,3):
  for n in range(1,4):
    for ks in itertools.product(range(3),repeat=n):
      print(j,ks,frame(j,list(ks)))
