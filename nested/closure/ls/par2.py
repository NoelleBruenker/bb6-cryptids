import sys,collections
sys.path.insert(0,'/mnt/project-files/bb6/nested/closure')
from hx4lib import *
import full
from par import leftend
def job(seed):
    jb,meta=mk(seed); st,N=jb; ev=[]; c=0
    try:
        for it in range(N):
            if st[0]=='C':
                c+=1
                if st[3].startswith('0010110'): ev.append(('X',c,st[1]%6))
                if leftend(st[2]): ev.append(('L',c,st[1]%6))
            st=full.fstep(st)
    except Exception: pass
    out=collections.Counter()
    Ls=[e[1] for e in ev if e[0]=='L']
    for e in ev:
        if e[0]!='X': continue
        nxt=[l for l in Ls if l>=e[1]]; prv=[l for l in Ls if l<=e[1]]
        out[('next',min(nxt[0]-e[1],20) if nxt else None, e[2])]+=1
        out[('prev',min(e[1]-prv[-1],20) if prv else None, e[2])]+=1
    return out
if __name__=='__main__':
    NJ=int(sys.argv[1]); sys.argv=[sys.argv[0],'0','0',sys.argv[2]]
    T=collections.Counter()
    with Pool(4) as p:
        for o in p.imap_unordered(job,range(7000,7000+NJ)): T+=o
    for k in sorted(T,key=str): print(k,T[k])
