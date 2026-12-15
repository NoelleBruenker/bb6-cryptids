from macro import step, Gap, cfg
from full import fstep
ex=[]
for r in (6,12,18,24):
  for m in range(1,12):
    for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[0],[2],[7],[1,0,1],[1,1,1,3],[0,0,1]):
      st=('P',r,[1]*m+x,''); prev=[]
      try:
        for it in range(2500):
          try: step(st)
          except Gap: ex.append((prev[-3:],st)) 
          prev.append(st); st=fstep(st)
      except Exception: pass
for p,s in ex[:4]:
    for q in p: print('   ',q[0],q[1],q[2][-6:],q[3][:30])
    print('GAP',s[0],s[1],s[2][-6:],s[3][:30]); print()
