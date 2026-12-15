import collections,re,sys
sys.path.insert(0,'.')
from macro import step
tab=collections.Counter(); shown=0
for r in (6,12,18,24):
  for m in range(1,12):
    for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[0],[2],[7],[1,0,1]):
      st=('P',r,[1]*m+x,''); hist=[]
      for it in range(2500):
        if st[0]=='C' and st[3].startswith('0010110'):
          ds=st[2]
          # position of last even digit from end
          pos=next((i for i,d in enumerate(ds) if d%2==0),None)
          tab[pos if pos is None or pos<6 else 'big']+=1
          if False:
            shown+=1
            for h in hist[-4:]+[st]: print('  ',h[0],h[1],h[2][-8:],h[3][:30])
            print()
        hist.append(st); st=step(st)
print(tab)
