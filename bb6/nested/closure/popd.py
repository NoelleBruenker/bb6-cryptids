import collections,re
from s2 import tok
from macro import step
from phi import phi
tab=collections.Counter(); ex=collections.defaultdict(list)
for r in (6,12,18,24,30):
  for m in range(1,13):
    for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[0],[2],[7],[1,0,1],[2,1],[4]):
      st=('P',r,[1]*m+x,'')
      try:
        for it in range(4000):
          if st[0]=='C' and not st[3].startswith('0010110'):
            tk=tok(st[3].rstrip('0')+'0')
            if len(tk)>1 and tk[0]=='W1' and tk[1][0]=='W' and int(tk[1][1:])%3==1 and int(tk[1][1:])>=4:
              p=phi(st[2]); tab[p]+=1
              if len(ex[p])<2: ex[p].append((st[1],st[2][-10:],tk[:4]))
          st=step(st)
      except Exception as e: pass
print(sorted(tab.items()))
for p in sorted(ex)[:6]: print(p,ex[p])
