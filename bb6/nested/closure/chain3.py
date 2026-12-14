from full import *
from chain import tmrun
for R in ['0110'+'0010','0110'+'001010','0110101010'+'0010','0110'+'00101010'+'0010']:
  for ds in ([0,1],[2,1],[0,1,1]):
    for r in (6,12):
      n=tmrun(cfg('Yg',r,ds,R),3000000)
      print(r,ds,R,'HALT at %s'%n if n else 'no halt')
