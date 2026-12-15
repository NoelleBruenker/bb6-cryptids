import sys,random,re
from tm import *
from gad import *
def snap(t,p,s):
    ks=[k for k,v in t.items() if v]; lo=min(ks); hh=max(max(ks),p)
    st=''.join(str(t.get(i,0)) for i in range(lo,hh+2))
    return split(toks(st,p-lo),'ABCDEF'[s])
def run(r,ds,maxn,K=6):
    t=build(r,ds); m=TM(t,len(t),1)
    hi=m.p; mode='asc'; M=m.p; best=None; mn=m.p; res=[]
    while m.n<maxn:
        b=m.t.get(m.p,0); x=T[(m.s,b)]
        if x is None: res.append(('HALT',)); return res
        if mode=='asc':
            if m.p>=M: M=m.p; best=(m.p,m.s,dict(m.t))
            elif m.p<M-K: res.append(snap(best[2],best[0],best[1])); mode='desc'; mn=m.p
        else:
            if m.p<mn: mn=m.p
            elif m.p>mn+K: mode='asc'; M=m.p; best=(m.p,m.s,dict(m.t))
        w,mv,ns=x; m.t[m.p]=w; m.p+=mv; m.s=ns; m.n+=1
        if m.p>hi:
            hi=m.p
            if m.s==1: s_=snap(m.t,m.p,m.s); res.append(('END',)+s_ if isinstance(s_,tuple) else 'END '+s_); return res
    res.append(('TIMEOUT',)); return res
if __name__=='__main__':
    random.seed(int(sys.argv[1])); N=int(sys.argv[2])
    from collections import Counter
    G=Counter(); ex={}; ends=Counter()
    for it in range(N):
        r=random.choice([6,12,18,24,30,36])
        L=random.randint(1,int(sys.argv[3]))
        ds=[1]+[random.choice([1,1,1,3,5,7]) for _ in range(L-1)]
        res=run(r,ds,400000)
        for x in res:
            if x[0] in('HALT','TIMEOUT'): print(x,r,ds); continue
            if x[0]=='END': ends[x[3]]+=1; continue
            g=re.sub(r'(?:10){2,}',lambda m:'(10)^%d'%(len(m.group(0))//2),x[2]); G[g]+=1; ex.setdefault(g,(r,ds,x))
    for g,c in G.most_common(): print(c,g,'  e.g.',ex[g][2][3][:4])
    print('ENDS',ends)
