import collections,re,sys
sys.path.insert(0,'.')
from macro import step, odds_split
tab=collections.Counter(); ex={}
def toks(T,k=3):
    out=[];i=0;T=T+'0000'
    for _ in range(k):
        if T.startswith('0010110',i): 
            m=re.match(r'0010110((?:10)*)',T[i:]); out.append('X'); i+=m.end(); continue
        m=re.match(r'00((?:10)*)',T[i:])
        if not m: out.append('?'+T[i:i+4]); break
        n=len(m.group(1))//2
        if n==0: out.append('E'); break
        out.append('W%d'%(n if n<4 else 4+n%3)); i+=m.end()
    return ' '.join(out)
def rtype(st):
    pre,ks=odds_split(st[2])
    if pre: return 'le%d'%min(pre[-1],2) if len(pre)==1 else 'gen%d'%min(pre[-1],2)
    return 'carry' if st[1]%6==3 else 'nest'
for r in (6,12,18,24):
  for m in range(1,12):
    for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[0],[2],[7],[1,0,1]):
      st=('P',r,[1]*m+x,''); n=0
      while n<3000:
        n+=1
        if st[0]=='C':
            nx=step(st)
            if nx[0]=='PC' and nx[2] and all(d%2 for d in nx[2]):
                key=(rtype(st), st[1]%6, toks(st[3]))
                tab[key]+=1; ex.setdefault(key,(st[2][-6:],st[3][:30]))
            st=nx; continue
        st=step(st)
for k,v in sorted(tab.items(),key=str): print(k,v,ex[k])
