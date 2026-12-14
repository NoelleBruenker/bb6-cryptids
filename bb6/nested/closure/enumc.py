from full import *
from chain import tmrun
import itertools
res=[]
for j in range(0,5):
  for k in range(0,4):
    for t0 in range(0,3):
      for rest in ['0010','001010','00101010100010','0010110'+'0010','00'+'1010'+'0010110'+'0010']:
        R='010'+'101010'*t0+rest
        n=tmrun(cfg('Yg',6*j+6,[2*k+1],R),3_000_000)
        if n: res.append((j,k,t0,rest,n)); print('HALT',j,k,t0,rest,n,flush=True)
print('halts',len(res))
