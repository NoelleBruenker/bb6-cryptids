import collections,random,sys
from multiprocessing import Pool
from full import fstep
from lenev import W
def tailsig(ds):
    i=len(ds)
    while i>0 and ds[i-1]%2==1: i-=1
    b = ds[i-1] if i>0 else None
    return (('b0' if b==0 else ('bE' if b is not None else 'nob')), 'all1' if all(d==1 for d in ds[i:]) else 'big', ds[i-2]%2 if i>=2 else None)
def run(job):
    st,N=job; inlev=False; mx=0; prevL=None; path=[]; cur=None; out=collections.Counter(); ex={}
    try:
        for it in range(N):
            if st[0]=='Yg' and st[1]==3 and all(d==0 for d in st[2]) and len(st[2])%2==1: inlev=True; mx=0; cur=None
            if st[0]=='C' and inlev:
                L=len(st[2])
                if cur is not None:
                    key=(cur[0],cur[1],L-cur[2],tuple(path)); out[key]+=1; ex.setdefault(key,(cur[3],st[2][-8:]))
                mx=max(mx,L); cur=(L-mx, tailsig(st[2]), L, st[2][-8:]); path=[]
            elif inlev: path.append(st[0])
            st=fstep(st)
    except Exception: pass
    return out,ex
if __name__=='__main__':
    random.seed(4); jobs=[]
    for _ in range(150):
        ds=[random.choice([1,1,1,3,3,5,7,9]) for _ in range(random.randint(1,40))]
        jobs.append((('P',random.choice([6,9,12,15,18,24,30]),ds,''),8000))
    O=collections.Counter(); E={}
    with Pool(4) as p:
        for o,e in p.imap_unordered(run,jobs,chunksize=4):
            O.update(o)
            for k,v in e.items(): E.setdefault(k,v)
    print('== from deficit state (L=max-1):')
    for k,v in sorted(O.items(),key=lambda x:-x[1]):
        if k[0]==-1: print(v,k,E[k])
    print('== cycles with dL=-1 from top state, by sig/path:')
    for k,v in sorted(O.items(),key=lambda x:-x[1]):
        if k[0]==0 and k[2]==-1: print(v,k[1],k[3],E[k])
