import collections
from s2 import tok
from full import *
tab=collections.Counter(); ex={}
for r in (6,12,18,24):
  for m in range(1,12):
    for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[0],[2],[7],[1,0,1]):
      st=('P',r,[1]*m+x,''); prev=None
      try:
        for it in range(2500):
          if st[0]=='C':
            T=st[3].rstrip('0')+'0'; tk=tok(T)
            hs=[i for i,t in enumerate(tk) if t[0]=='H']
            f=tk[0]; fc = 'X' if f=='X' else f[0]+str(int(f[1:])%3)
            key=(fc, tuple(hs), prev[0])
            tab[key]+=1; ex.setdefault(key,(prev[0],prev[3][:24],tk[:6]))
          prev=st; st=fstep(st)
      except Exception as e: pass
for k,v in sorted(tab.items(),key=str): print(v,k,ex[k])
