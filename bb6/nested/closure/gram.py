import collections,re,itertools
from s2 import tok
from full import *
def shape(tk):
    out=[]
    for k,g in itertools.groupby(tk):
        n=len(list(g)); out.append(k if n==1 else '%s*%d'%(k,n) if n<3 else k+'+')
    return ' '.join(out)
tab=collections.Counter()
for r in (6,12,18):
  for m in range(1,9):
    for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[0],[2]):
      st=('P',r,[1]*m+x,'')
      try:
        for it in range(1500):
          if st[0]=='C':
            T=st[3].rstrip('0')+'0'
            tab[shape(tok(T))]+=1
          st=fstep(st)
      except Exception: pass
print(len(tab))
pass
print('---- fronts')
fr=collections.Counter()
for k,v in tab.items(): fr[k.split(' ')[0]]+=v
print(fr)
print('---- crossable fronts')
for k,v in tab.items():
    f=k.split(' ')[0]
    if f[0]=='W' and int(f[1:].rstrip('+*0123456789') or f[1])%3==2: print(v,k)
