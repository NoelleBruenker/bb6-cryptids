import collections
import full
from full import *
tab=collections.Counter()
for r in (6,12,18,24):
  for m in range(1,12):
    for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[0],[2],[7],[1,0,1]):
      st=('P',r,[1]*m+x,'')
      try:
        for it in range(2500):
          if st[0]=='Dp': tab[('Dp',(st[3]+'0000')[:4], st[3].strip('0')=='')]+=1
          st=fstep(st)
      except Exception as e: tab['exc '+type(e).__name__]+=1
print(tab, getattr(full,'FB',None))
