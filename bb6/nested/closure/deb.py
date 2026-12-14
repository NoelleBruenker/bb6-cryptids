import collections
from macro import step, Gap
from full import fstep, tm_to_C
from macro import cfg
from s2 import tok
from phi import phi
tab=collections.Counter(); ex={}
for r in (6,12,18,24):
  for m in range(1,12):
    for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[0],[2],[7],[1,0,1],[1,1,1,3],[0,0,1]):
      st=('P',r,[1]*m+x,'')
      try:
        for it in range(2500):
          try: nx=step(st)
          except Gap:
            nx=fstep(st)
            a=tok(st[3].rstrip('0')+'0'); b=tok(nx[3].rstrip('0')+'0') if nx[3] else ['END']
            # digits relation
            S=st[2]; D=nx[2]; i=0
            while i<min(len(S),len(D)) and S[i]==D[i]: i+=1
            key=(st[0], tuple(a[:2]), tuple(b[:2]), tuple(S[i:]), tuple(D[i:]), nx[1]-st[1], len(a)-len(b))
            tab[key]+=1
          st=nx
      except Exception as e: tab[('EXC',str(e)[:30])]+=1
for k,v in sorted(tab.items(),key=lambda x:-x[1]): print(v,k)
