import collections,re
from s2 import tok
from macro import step
from phi import phi
tab=collections.Counter(); ex={}
for r in (6,12,18):
  for m in range(1,10):
    for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[0],[2]):
      st=('P',r,[1]*m+x,''); hist=[]
      for it in range(2000):
        nx=step(st)
        if nx[0]=='C' and nx[3].startswith('0010110'):
            j=len(re.match(r'0010110((?:10)*)',nx[3]).group(1))//2
            if j%3==2:
                # find walker state and preceding C
                i=len(hist)-1
                while hist[i][0]!='C': i-=1
                C0=hist[i]; f=tok(C0[3].rstrip('0')+'0')[:2]
                key=(tuple(f), st[0], phi(C0[2]), phi(nx[2]))
                tab[key]+=1; ex.setdefault(key,(C0[2][-8:], nx[2][-8:]))
        hist.append(st); hist=hist[-20:]; st=nx
for k,v in sorted(tab.items(),key=lambda x:-x[1])[:30]: print(v,k,ex[k])
