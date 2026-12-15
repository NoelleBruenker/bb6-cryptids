import sys,collections,itertools,random
from multiprocessing import Pool
from hunt3 import run
if __name__=='__main__':
    random.seed(int(sys.argv[1])); jobs=[]
    for _ in range(int(sys.argv[2])):
        a=random.randint(1,8); b=random.randint(3,40); c=random.randint(3,60)
        d1=random.choice([3,5,3]); d2=random.choice([3,5,7,1])
        jobs.append((('P',random.choice([6,12,18]),[1]*a+[d1]+[1]*b+[d2]+[1]*c,''),int(sys.argv[3])))
    tot=collections.Counter(); exs={}
    with Pool(4) as p:
        for s,e in p.imap_unordered(run,jobs,chunksize=2):
            tot.update(s)
            for k,v in e.items(): exs.setdefault(k,v)
    print(len(jobs),dict(tot),exs,flush=True)
