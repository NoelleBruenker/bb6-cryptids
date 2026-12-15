import random, collections
from macro import step, cfg
from val import tm_from
random.seed(1); bad=collections.Counter(); ok=0
for r in (6,12,18):
  for m in range(1,9):
    for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[0],[2]):
      st=('P',r,[1]*m+x,'')
      for it in range(2500):
        nx=step(st)
        if random.random()<0.05 or st[0]=='Aw' or (st[0]=='PC' and nx[0]=='C'):
          res=tm_from(cfg(*st),cfg(*nx),10**6)
          if res in (None,'HALT') : bad[(st[0],nx[0],str(res))]+=1
          else: ok+=1
        st=nx
print('ok',ok,'bad',bad)
