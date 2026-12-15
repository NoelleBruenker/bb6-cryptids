import sys,collections
sys.path.insert(0,'/mnt/project-files/bb6/nested/closure')
from hx4lib import *
import full
def leftend(ds):
    i=len(ds)
    while i>0 and ds[i-1]%2: i-=1
    return i<=1   # pre empty (all odd) or Y empty
def job(seed):
    jb,meta=mk(seed); st,N=jb; out=collections.Counter(); c=0; cl=0
    try:
        for it in range(N):
            if st[0]=='C':
                c+=1
                if st[3].startswith('0010110'):
                    for m in (2,4,8): out[('X',m,(c-cl)%m)]+=1
                if leftend(st[2]):
                    for m in (2,4,8): out[('LE',m,(c-cl)%m)]+=1
                    cl=c
            st=full.fstep(st)
    except Exception as e: out['EXC']+=1
    return out
if __name__=='__main__':
    NJ=int(sys.argv[1]); sys.argv=[sys.argv[0],'0','0',sys.argv[2]]
    T=collections.Counter()
    with Pool(4) as p:
        for o in p.imap_unordered(job,range(7000,7000+NJ)): T+=o
    for k in sorted(T,key=str): print(k,T[k])
