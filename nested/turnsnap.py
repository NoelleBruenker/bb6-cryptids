import sys,re
from tm import *
def parse(s, head):
    # s: tape string starting at first 1 ; head index into s
    out=[]; i=0; n=len(s)
    m=re.match(r'1+',s); out.append('r%d'%m.end()); i=m.end()
    def at_head(j0,j1): return j0<=head<j1
    while i<n:
        # passed word 0 0 (10)^m  (m>=1)
        m=re.compile(r'00((?:10)+)(?=0|$)').match(s,i)
        if m and not at_head(i,m.end()):
            out.append('w%d'%(len(m.group(1))//2)); i=m.end(); continue
        m=re.compile(r'0(1+)(?=0|$)').match(s,i)
        if m and not at_head(i,m.end()):
            L=len(m.group(1)); out.append(str((L-2)//3) if L%3==2 else '?%d'%L); i=m.end(); continue
        # raw char
        if i==head: out.append('<%s>'%s[i])
        else: out.append(s[i])
        i+=1
    # merge raw chars
    res=[];buf=''
    for t in out:
        if len(t)==1 or t.startswith('<'):
            buf+=t
        else:
            if buf: res.append('['+buf+']'); buf=''
            res.append(t)
    if buf: res.append('['+buf+']')
    return ' '.join(res)
def run(r,ds,maxn=10**6,only_deep=False):
    t=build(r,ds); m=TM(t,len(t),1); lastmv=1; hi=m.p
    while m.n<maxn:
        b=m.t.get(m.p,0); x=T[(m.s,b)]
        if x is None: print('HALT',m.n); return
        w,mv,ns=x
        if lastmv==1 and mv==-1:
            ks=[k for k,v in m.t.items() if v]; lo=min(ks); hh=max(max(ks),m.p)
            s=''.join(str(m.t.get(i,0)) for i in range(lo,hh+2))
            print(m.n,'ABCDEF'[m.s],parse(s,m.p-lo))
        m.t[m.p]=w; m.p+=mv; m.s=ns; m.n+=1; lastmv=mv
        if m.p>hi:
            hi=m.p
            if m.s==1: print('END',m.n); return
if __name__=='__main__':
    run(int(sys.argv[1]), list(map(int,sys.argv[2].split(','))))
