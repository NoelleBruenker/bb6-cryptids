from s2 import tok
from full import *
nd=0
for r in (6,12,18,24):
  for m in range(1,10):
    for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[7],[0],[2],[1,0,1]):
      st=('P',r,[1]*m+x,'')
      try:
        prev=None
        for it in range(1200):
          T=st[3].rstrip('0')+'0'; tk=tok(T)
          for i in range(1,len(tk)-1):
            if tk[i]=='W1' and tk[i+1][0] in 'WX' and nd<6 and st[0]=='C':
                print('DEEP',prev[0],prev[3][:20],'|',st[2][-6:],tk[:9]); nd+=1; break
          prev=st; st=fstep(st)
      except Exception: pass
