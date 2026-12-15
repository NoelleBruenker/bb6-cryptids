import sys
from tm import *
from turnsnap import parse
def snapstr(m):
    ks=[k for k,v in m.t.items() if v]; lo=min(ks); hh=max(max(ks),m.p)
    s=''.join(str(m.t.get(i,0)) for i in range(lo,hh+2))
    return '%d %s %s'%(m.n,'ABCDEF'[m.s],parse(s,m.p-lo))
def run(r,ds,maxn=10**7,K=6,out=print,tape=None):
    if tape is None:
        t=build(r,ds); m=TM(t,len(t),1)
    else: m=tape
    hi=m.p; mode='asc'; M=m.p; best=None; mn=m.p
    while m.n<maxn:
        b=m.t.get(m.p,0); x=T[(m.s,b)]
        if x is None: out('HALT %d'%m.n); return
        if mode=='asc':
            if m.p>=M: M=m.p; best=(m.n,m.p,m.s,dict(m.t))
            elif m.p<M-K:
                n0,p0,s0,t0=best; mm=TM([],0,0); mm.t=t0; mm.p=p0; mm.s=s0; mm.n=n0
                out(snapstr(mm)); mode='desc'; mn=m.p
        else:
            if m.p<mn: mn=m.p
            elif m.p>mn+K: mode='asc'; M=m.p; best=(m.n,m.p,m.s,dict(m.t))
        w,mv,ns=x
        m.t[m.p]=w; m.p+=mv; m.s=ns; m.n+=1
        if m.p>hi:
            hi=m.p
            if m.s==1: out('END %d %s'%(m.n,snapstr(m))); return
if __name__=='__main__':
    run(int(sys.argv[1]), list(map(int,sys.argv[2].split(','))))
