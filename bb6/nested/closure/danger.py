import itertools,collections,random
from multiprocessing import Pool
from wcheck import run
W=lambda n:'00'+'10'*n
jobs=[]
random.seed(3)
for _ in range(400):
    tail=''.join(W(random.choice([2,2,2,5,8]))*random.randint(0,3)+W(random.choice([1,1,4])) for _ in range(random.randint(1,3)))
    T=W(3)+W(1)+W(2)*random.randint(0,3)+W(1)+tail+W(1)
    ds=[random.choice([0,1,1,1,2,3,5]) for _ in range(random.randint(1,6))]
    jobs.append((('C',random.choice([3,3,9,6,12,18]),ds,T),6000))
tot=collections.Counter(); exs={}
with Pool(4) as p:
    for s,e in p.imap_unordered(run,jobs,chunksize=4):
        tot.update(s)
        for k,v in e.items(): exs.setdefault(k,v)
for k,v in sorted(tot.items(),key=str): print(k,v,exs.get(k,''))
