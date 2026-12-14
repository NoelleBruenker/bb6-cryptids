from full import fstep, Halt
import full, itertools
res={}
for j in range(0,3):
  for n in range(1,4):
    for ks in itertools.product(range(3),repeat=n):
      for fold,parent in [(1,''),(4,'0010'),(7,'0010'),(1,'0010'),(4,'0010100010'),(1,'0010100010'),(4,'00101010100010'),(1,'00101010101010100010'),(4,'00101010101010100010'),(10,'0010')]:
        st=('C',6*j+6,[2*k+1 for k in ks],'00'+'10'*fold+parent)
        try:
          for it in range(5000): st=fstep(st)
          r='ok'
        except Halt as h: r='HALT %s'%h; print('HALT',j,ks,fold,parent,h)
        except Exception as e: r='EXC'
        res[r]=res.get(r,0)+1
print(res, full.FB)
