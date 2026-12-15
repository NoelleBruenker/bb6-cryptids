import sys, collections
from full import *
def front(T):
    if T.startswith('0010110'): return 'X'
    if T.startswith('001010'): return 'W2'
    if T.startswith('0010'): return 'F'
    return T[:5]
if __name__=="__main__":
  tab=collections.defaultdict(collections.Counter)
  starts=[('P',r,[1]*m+x,'') for r in (3,6,12,18,24) for m in range(1,14) for x in ([],[3],[1,3],[5],[0,1],[2])]
  for st in starts:
      depth=0
      try:
          for it in range(3000):
              if st[0]=='C':
                  ds=st[2]; f=front(st[3])
                  feats={'len%2':len(ds)%2,'sum%2':sum(ds)%2,'r%6':st[1]%6,'sum%3':sum(ds)%3,'len%3':len(ds)%3,
                         'Tlen%2':len(st[3].rstrip('0'))%2,'nev%2':sum(1 for d in ds if d%2==0)%2,
                         'cells%2':(st[1]+sum(3*d+3 for d in ds))%2,'cells%3':(st[1]+sum(3*d+3 for d in ds))%3,
                         'cellsT%2':(st[1]+sum(3*d+3 for d in ds)+len(st[3].rstrip('0')))%2}
                  for k,v in feats.items(): tab[k][(f,v)]+=1
              st=fstep(st)
      except Exception: pass
  for k,c in tab.items():
      print(k, sorted(c.items()))
  