import collections,re
from full import *
def tok(T):
    out=[];i=0
    if T.startswith('0010110'): out.append('X'); i=7
    while i<len(T):
        m=re.compile(r'00((?:10)*)').match(T,i)
        if m and m.end()>i+2: out.append('W%d'%(len(m.group(1))//2)); i=m.end(); continue
        m=re.compile(r'0((?:10)+)').match(T,i)
        if m: out.append('H%d'%(len(m.group(1))//2)); i=m.end(); continue
        out.append('?'+T[i:i+4]); break
    return out
if __name__=="__main__":
    tab=collections.Counter(); ex={}
    starts=[('P',r,[1]*m+x,'') for r in (6,12,18,24) for m in range(1,10) for x in ([],[3],[1,3],[0,1],[5],[1,1,3],[7],[0],[2],[1,0,1])]
    prev=None
    for st in starts:
        try:
            prev=None
            for it in range(1200):
                T=st[3].rstrip('0'); tk=tok(T)
                for i in range(len(tk)-1):
                    if tk[i]=='W1' and tk[i+1][0] in 'WX':
                        key=(st[0],i,prev[0] if prev else None); tab[key]+=1
                tab[('bad',)] += any(t[0]=='?' for t in tk)
                prev=st; st=fstep(st)
        except Exception as e: pass
    for k,v in sorted(tab.items(),key=str): print(k,v)
