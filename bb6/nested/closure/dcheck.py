from full import tm_to_C
from macro import cfg
import random
bad=0;n=0
for q in range(0,5):
  for m in range(1,9):
    for rest in ['', '0010','001010','00101010001010','0010101010']:
      for ds in ([1],[0,1],[3,1,1],[2],[1,1,0]):
        T='0'+'10'*(3*q+2)+'00'+'10'*m+rest
        got=tm_to_C(cfg('Aw',6,ds,T))
        exp=('C',6,ds+[1]+[0]*(2*q),('00'+'10'*(m+1)+rest).rstrip('0'))
        n+=1
        if got!=exp:
            bad+=1
            if bad<5: print(q,m,rest,ds,got,exp)
print('checked',n,'bad',bad)
