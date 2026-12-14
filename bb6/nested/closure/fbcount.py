import full
from full import fstep
n=0
for r in (6,12,18,24):
  for m in range(1,12):
    for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[0],[2],[7],[1,0,1],[1,1,1,3],[0,0,1]):
      st=('P',r,[1]*m+x,'')
      try:
        for it in range(2500): st=fstep(st); n+=1
      except Exception as e: print('EXC',e)
print(n, full.FB)
