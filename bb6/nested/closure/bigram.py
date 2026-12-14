import collections
from s2 import tok
from full import *
import full
def cls(t):
    if t=='X': return 'X'
    if t[0]=='?': return t
    n=int(t[1:]); return t[0]+(str(n) if n<=2 else 'c%d'%(n%3))
pairs=collections.Counter(); fronts=collections.Counter()
for r in (6,12,18,24):
  for m in range(1,12):
    for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[0],[2],[7],[1,0,1],[1,1,1,3],[0,0,1]):
      st=('P',r,[1]*m+x,'')
      try:
        for it in range(2500):
          if st[0]=='C':
            T=st[3].rstrip('0')+'0'; tk=[cls(t) for t in tok(T)]+['END']
            fronts[tk[0]]+=1
            for a,b in zip(tk[1:],tk[2:]): pairs[(a,b)]+=1
            pairs[('F:'+tk[0],tk[1])]+=1
          st=fstep(st)
      except Exception as e: pass
for k,v in sorted(pairs.items()): print(k,v)
print(full.FB)
