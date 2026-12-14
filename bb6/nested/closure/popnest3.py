from s2 import tok
from macro import step, odds_split
import random, collections
def full_level(j, ks, maxit=60000):
    st=('C',6*j+6,[2*k+1 for k in ks],'0010'); st=step(st); nests=[]
    for it in range(maxit):
        st=step(st)
        if st[0]=='C':
            T=st[3]; isX=T.startswith('0010110')
            tk=None if isX else tok(T.rstrip('0')+'0')
            pre,_=odds_split(st[2])
            if not pre and st[1]>=6 and st[1]%6==0:
                f='X' if isX else tk[0]; fc='X' if isX else 'W%d'%(int(f[1:])%3)
                nests.append((st[1],len(st[2]),set(st[2])=={1},fc))
            if tk is not None and len(tk)<=2: return ('pop',it,nests)
    return ('timeout',nests)
random.seed(5); tab=collections.Counter(); ex={}
for trial in range(300):
    j=random.randrange(0,4); n=random.randrange(1,30)
    ks=[random.choice([0,0,0,0,0,0,1,2,3]) for _ in range(n)]
    res=full_level(j,ks)
    for nst in res[-1]:
        tab[nst]+=1; ex.setdefault(nst,(j,ks))
    tab[res[0]]+=1
for k,v in sorted(tab.items(),key=str): print(v,k,ex.get(k,''))
