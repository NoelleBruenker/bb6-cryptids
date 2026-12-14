import collections
from s2 import tok
from full import *
tab=collections.Counter()
for r in (6,12,18,24):
  for m in range(1,12):
    for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[0],[2],[7],[1,0,1],[1,1,1,3],[0,0,1]):
      st=('P',r,[1]*m+x,'')
      try:
        for it in range(2500):
          if st[0]=='C':
            tk=tok(st[3].rstrip('0')+'0')+['END']
            f=tk[0]
            if f[0]=='W' and int(f[1:])%3==0 and int(f[1:])>0:
                t1=tk[1]; 
                if t1[0]=='W' and int(t1[1:])%3==1: tab[('b',t1,tk[2][0])]+=1
                else: tab[('b-other',t1[0])]+=1
          st=fstep(st)
      except Exception: pass
print(tab)
