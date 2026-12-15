import sys,collections,random,re
sys.path.insert(0,'/mnt/project-files/bb6/nested/closure')
from hx4lib import *
import full
def rl(ds):
    out=[]
    for d in ds:
        if out and out[-1][0]==d: out[-1][1]+=1
        else: out.append([d,1])
    return ' '.join('%d^%d'%(a,b) if b>1 else str(a) for a,b in out)
def job(seed):
    jb,meta=mk(seed); st,N=jb; out=collections.Counter(); hist=[]
    try:
        for it in range(N):
            hist=(hist+[st[0]])[-6:]
            if st[0]=='C' and st[3].startswith('0010') and not st[3].startswith('00101') and st[3][4:].strip('0'):
                ds=st[2]; ev=[i for i,d in enumerate(ds) if d%2==0]
                if len(ev)<=1: out[(rl(ds[-14:]),len(ds)>14,st[1]%6,'/'.join(hist))]+=1
            st=full.fstep(st)
    except Exception as e: out[('X',repr(e)[:60])]+=1
    return out
if __name__=='__main__':
    NJ=int(sys.argv[1]); sys.argv=[sys.argv[0],'0','0',sys.argv[2]]
    T=collections.Counter(); s0=int(sys.argv[1]) if False else 0
    with Pool(4) as p:
        for o in p.imap_unordered(job,range(1000,1000+NJ)): T+=o
    for k,v in sorted(T.items(),key=lambda x:-x[1]): print(v,k)
