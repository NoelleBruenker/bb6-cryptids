from s2 import tok
from macro import step
from phi import phi
import itertools,re
I=re.compile(r'(?:(?:W2)*W1)*E$')
def tc(t):
    if t[0]=='?': return '?'
    n=int(t[1:]); return t[0]+('1' if n%3==1 else '2' if n%3==2 else '0')
def gram(T):
    if T.startswith('0010110'):
        mm=re.match(r'0010110((?:10)*)',T); rest=T[mm.end():]
        cls=['X']+([tc(t) for t in tok(rest.rstrip('0')+'0')] if rest.strip('0') else [])
    else: cls=[tc(t) for t in tok(T.rstrip('0')+'0')]
    f=cls[0]; s=''.join(cls[1:])+'E'
    if f in('X','W1'): return bool(I.match(s))
    if f=='W2': return s=='E' or (cls[1][0]=='H' and bool(I.match(''.join(cls[2:])+'E')))
    if f=='W0': return s=='W1E' or (s.startswith('W2') and bool(I.match(s)))
    return False
bad=0; nests=0
for j in range(0,3):
  for n in range(1,4):
    for ks in itertools.product(range(3),repeat=n):
      for fold,parent in [(1,''),(4,'0010'),(7,'0010'),(1,'0010'),(4,'0010100010'),(1,'0010100010'),(4,'00101010100010'),(1,'00101010101010100010'),(4,'00101010101010100010'),(10,'0010')]:
          st=('C',6*j+6,[2*k+1 for k in ks],'00'+'10'*fold+parent)
          for it in range(3000):
            if st[0]=='C' and not gram(st[3]):
                bad+=1; print('BAD',j,ks,fold,parent,it,st[1],st[2][-8:],st[3][:40]); break
            try: st=step(st)
            except Exception as e: print('EXC',j,ks,fold,e); break
print('bad',bad)
