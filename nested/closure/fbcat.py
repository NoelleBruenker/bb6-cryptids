import sys, collections, random
import full
from full import *
from macro import step, Gap, cfg
log=collections.Counter(); ex={}
def fstep2(st):
    try: return step(st)
    except Gap as g:
        nx=tm_to_C(cfg(*st))
        key=(st[0], st[3][:14], '->', nx[3][:14] if nx else None)
        log[key]+=1; ex.setdefault(key,(st[1],st[2][-4:],nx[1] if nx else None,nx[2][-6:] if nx else None))
        return nx
random.seed(1)
for r in [3,6,9,12,15,18,24,30]:
  for m in range(1,16):
    for pat in ([1]*m, [1]*m+[3], [3]+[1]*m, [1,3]+[1]*m,[random.choice([1,1,1,3,5]) for _ in range(m)]):
      st=('P',r,list(pat),'')
      try:
        for it in range(3000): st=fstep2(st)
      except Exception as e: print('EXC',e)
for k,v in log.most_common(40): print(v,k,ex[k])
