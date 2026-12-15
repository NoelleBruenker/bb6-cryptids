import collections,random
from multiprocessing import Pool
from full import fstep
from lenev2 import run
if __name__=='__main__':
    random.seed(11); jobs=[]
    for _ in range(200):
        ds=[random.choice([1,1,1,3,3,5,7,9]) for _ in range(random.randint(1,40))]
        jobs.append((('P',random.choice([6,9,12,15,18,24,30]),ds,''),8000))
    H={w:collections.Counter() for w in (1,2,3,4,6,8)}; lv=0
    with Pool(4) as p:
        for out in p.imap_unordered(run,jobs,chunksize=4):
            for Ls in out:
                lv+=1
                for w in H:
                    for i in range(len(Ls)-w): H[w][(i<20, Ls[i+w]-Ls[i])]+=1
    for w in H:
        for early in (True,False):
            c={d:v for (e,d),v in H[w].items() if e==early}
            print(w,'early' if early else 'late','min',min(c),sorted(c.items())[:5])
