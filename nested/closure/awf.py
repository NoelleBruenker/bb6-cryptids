import collections
from s2 import tok
from full import *
tab=collections.Counter()
for r in (6,12,18,24):
  for m in range(1,12):
    for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[0],[2],[7],[1,0,1]):
      st=('P',r,[1]*m+x,'')
      try:
        for it in range(2500):
          if st[0]=='Aw':
            T=st[3].rstrip('0')+'0'
            tk=tok(T) if T!='0' else ['blank']
            tab[tk[0][0] if tk[0]!='blank' else 'blank']+=1
          st=fstep(st)
      except Exception: pass
print(tab)
