import collections,re
from s2 import tok
from macro import step
from phi import phi
mn=collections.defaultdict(lambda:10**18); cnt=collections.Counter(); rat=collections.defaultdict(list)
for r in (6,12,18):
  for m in range(1,10):
    for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[0],[2]):
      st=('P',r,[1]*m+x,'')
      for it in range(2000):
        if st[0]=='C':
          T=st[3]
          if T.startswith('0010110'): f='X'; n=len(re.match(r'0010110((?:10)*)',T).group(1))//2
          else:
            t0=tok(T.rstrip('0')+'0')[0]; n=int(t0[1:]); f='W%d'%(n%3)
          p=phi(st[2]); key=(f, n if n<6 else '6+')
          mn[key]=min(mn[key],p); cnt[key]+=1
        st=step(st)
for k in sorted(mn,key=str): print(k,cnt[k],'minPhi',mn[k])
