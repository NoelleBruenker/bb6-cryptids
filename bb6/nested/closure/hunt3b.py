import sys,collections,itertools
from multiprocessing import Pool
from hunt3 import run
if __name__=='__main__':
    r=int(sys.argv[1]); N=int(sys.argv[2])
    jobs=[]
    for n in range(1,4):
        for ds in itertools.product([0,1,2,3,5,7,9,11],repeat=n):
            jobs.append((('P',r,list(ds),''),N))
    tot=collections.Counter(); exs={}
    with Pool(4) as p:
        for s,e in p.imap_unordered(run,jobs,chunksize=8):
            tot.update(s)
            for k,v in e.items(): exs.setdefault(k,v)
    print('r',r,len(jobs),dict(tot),exs,flush=True)
