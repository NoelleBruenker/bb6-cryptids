import collections,re
from s2 import tok
from macro import step, odds_split
tab=collections.Counter(); ex={}
for r0 in (6,12,18):
  for m in range(1,10):
    for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[0],[2]):
      st=('P',r0,[1]*m+x,'')
      for it in range(3000):
        if st[0]=='C':
          pre,ks=odds_split(st[2])
          if not pre:
            T=st[3]; tk=tok(T.rstrip('0')+'0')
            kind = 'nest' if st[1]>=6 and st[1]%6==0 else 'r3' if st[1]==3 else 'r9+'
            key=(kind, st[1], tuple(ks) if len(tk)>1 else len(ks), tk[0], len(tk)>1)
            tab[key]+=1; ex.setdefault(key,(st[1],ks[:6],tk[:6]))
        st=step(st)
for k,v in sorted(tab.items(),key=str): print(v,k,ex[k])
