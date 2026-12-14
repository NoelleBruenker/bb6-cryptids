import collections,re
from s2 import tok
from macro import step
def tc(t):
    if t=='X': return 'X'
    if t[0]=='?': return '?'
    n=int(t[1:]); return t[0]+('1' if n%3==1 else '2' if n%3==2 else '0')
I=re.compile(r'(?:(?:W2)*W1)*E$')
tab=collections.Counter(); ex={}
for r in (6,12,18,24):
  for m in range(1,12):
    for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[0],[2],[7],[1,0,1],[1,1,1,3],[0,0,1]):
      st=('P',r,[1]*m+x,''); prev=None
      for it in range(2500):
        if st[0]=='C':
          T=st[3]
          if T.startswith('0010110'):
              mm=re.match(r'0010110((?:10)*)',T); tk=['X']+(tok(T[mm.end():].rstrip('0')+'0') if T[mm.end():].strip('0') else [])
          else: tk=tok(T.rstrip('0')+'0')
          cls=[tc(t) for t in tk]
          f=cls[0]; i=1
          if cls[0]=='W2' and len(cls)>1 and cls[1][0]=='H': f='W2H'+cls[1][1]; i=2
          s=''.join(cls[i:])+'E'
          key=(f, bool(I.match(s)), s[:4] if f[0]=='W' and f[1] in '02' else '')
          tab[key]+=1
          if not I.match(s): ex.setdefault(key,(T[:40],cls[:8]))
        prev=st; st=step(st)
for k,v in sorted(tab.items()): print(k,v,ex.get(k,''))
