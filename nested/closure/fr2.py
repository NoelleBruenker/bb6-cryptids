import collections,re,sys
sys.path.insert(0,'.')
from macro import step, odds_split
tab=collections.Counter(); ex={}
def fcls(T):
    if T.startswith('0010110'): return 'X'
    m=re.match(r'00((?:10)*)',T+'00'); n=len(m.group(1))//2
    return 'W%d'%(n if n<4 else 4+n%3)
def rtype(st):
    pre,ks=odds_split(st[2])
    if pre: return 'le' if len(pre)==1 else 'gen'
    return 'carry' if st[1]%6==3 or st[1]==3 else 'nest'
for r in (6,12,18,24):
  for m in range(1,12):
    for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[0],[2],[7],[1,0,1]):
      st=('P',r,[1]*m+x,''); lastC=None; n=0
      while n<3000:
        n+=1
        if st[0]=='C':
            ao=all(d%2 for d in st[2]) and st[2]!=[]
            if lastC is not None:
                key=(fcls(st[3]), ao, st[1]%6, lastC)
                tab[key]+=1
            nx=step(st)
            lastC=(rtype(st), all(d%2 for d in nx[2]) if isinstance(nx[2],list) and nx[2] else None, nx[1]%6)
            st=nx; continue
        st=step(st)
for k,v in sorted(tab.items(),key=str):
    if k[0]=='X' or k[1]: print(k,v)
