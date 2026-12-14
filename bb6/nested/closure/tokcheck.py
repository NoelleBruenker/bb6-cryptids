import sys, collections, random, re
from full import *
from macro import cfg
bad=collections.Counter(); tot=0
random.seed(2)
for r in [3,6,9,12,15,18,24,30]:
  for m in range(1,16):
    for pat in ([1]*m, [1]*m+[3], [3]+[1]*m, [1,3]+[1]*m,[random.choice([1,1,1,3,5]) for _ in range(m)]):
      st=('P',r,list(pat),'')
      try:
        for it in range(3000):
            st=fstep(st)
            if st[0]=='C':
                tot+=1
                if not re.fullmatch(r'(?:0|10|0010110)*',st[3]): bad[st[3][:20]]+=1
      except Exception as e: print('EXC',e)
print(tot, bad.most_common(10))
