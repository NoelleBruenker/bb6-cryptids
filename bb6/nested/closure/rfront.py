import collections,random
from multiprocessing import Pool
from full import fstep
from nestlog import toks
def odd(ds): return all(d%2 for d in ds)
def job(seed):
    random.seed(seed); C=collections.Counter()
    ds=[random.choice([1,1,1,3,3,5,7,9]) for _ in range(random.randint(1,40))]
    st=('P',random.choice([6,9,12,15,18,24,30]),ds,'')
    try:
        for it in range(8000):
            if st[0]=='C':
                tk=toks(st[3]); f=tk[0] if tk else 'E'
                fc = 'E' if f=='E' else ('X' if f=='X' else f[0]+str(int(f[1:])%3))
                C[(fc, st[1]%6, 'WRAP' if odd(st[2]) else '-')]+=1
            st=fstep(st)
    except Exception as e: C['exc '+type(e).__name__]+=1
    return C
if __name__=='__main__':
    T=collections.Counter()
    with Pool(4) as p:
        for c in p.imap_unordered(job,range(200)): T.update(c)
    for k,v in sorted(T.items(),key=str): print(k,v)
