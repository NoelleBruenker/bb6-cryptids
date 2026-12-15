import collections,random,sys
from multiprocessing import Pool
from lenev2 import run
from lenev import W
if __name__=='__main__':
    random.seed(int(sys.argv[1])); jobs=[]
    for _ in range(150):
        ds=[random.choice([1,1,1,3,3,5,7,9]) for _ in range(random.randint(1,40))]
        jobs.append((('P',random.choice([6,9,12,15,18,24,30]),ds,''),8000))
    for _ in range(150):
        tail=''.join(W(random.choice([2,2,2,5,8]))*random.randint(0,3)+W(random.choice([1,1,4])) for _ in range(random.randint(1,3)))
        T=W(3)+W(1)+W(2)*random.randint(0,3)+W(1)+tail+W(1)
        ds=[random.choice([0,1,1,1,2,3,5]) for _ in range(random.randint(1,6))]
        jobs.append((('C',random.choice([3,3,9,6,12,18]),ds,T),6000))
    dd=collections.Counter(); lv=0; ex={}
    with Pool(4) as p:
        for out in p.imap_unordered(run,jobs,chunksize=4):
            for Ls in out:
                lv+=1; mx=-1; worst=0
                for i,L in enumerate(Ls):
                    mx=max(mx,L); worst=min(worst,L-mx)
                    if L-mx<=-2: ex.setdefault(L-mx,(Ls[:i+1][-20:],i))
                dd[worst]+=1
    print('levels',lv,'max drawdown dist',sorted(dd.items()))
    for k,v in ex.items(): print(k,v)
