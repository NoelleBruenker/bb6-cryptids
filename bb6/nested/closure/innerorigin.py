from s2 import tok
from macro import step, odds_split
import collections
seen=collections.Counter()
for r0 in (6,12,18,24):
  for m in range(1,10):
    for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[0],[2]):
      st=('P',r0,[1]*m+x,''); hist=[]
      for it in range(4000):
        if st[0]=='C':
          pre,ks=odds_split(st[2])
          if not pre and st[1]>=6 and st[1]%6==0 and not st[3].startswith('0010110') and len(tok(st[3].rstrip('0')+'0'))>1:
            # find last nest before this (C state wrap with nest)
            k=len(hist)-1
            while k>=0 and not (hist[k][0]=='Yg' and hist[k][1]==3 and set(hist[k][2])=={0}): k-=1
            src=hist[k-1] if k>0 else None
            key=(st[1],len(st[2]),tok(st[3].rstrip('0')+'0')[0], (src[1],len(src[2]),tuple(sorted(set(src[2])))) if src else None, len(hist)-k)
            seen[key]+=1
        hist.append(st); st=step(st)
for k,v in sorted(seen.items(),key=str): print(v,k)
