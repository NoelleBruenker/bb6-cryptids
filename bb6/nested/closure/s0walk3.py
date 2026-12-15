import collections,sys
from multiprocessing import Pool
import s0walk2 as w
w.TAILS=[(3,[1,1,0,0]),(3,[1,1,2]),(3,[0,2,1,1]),(6,[1,1]),(9,[3,1]),(6,[]),(3,[0,1])]
def no1111(n):
    out=['']
    for _ in range(n): out=[s+c for s in out for c in '01' if not (s+c).endswith('1111')]
    return out
if __name__=='__main__':
    n=int(sys.argv[1]); fr=[s+'0010' for s in no1111(n)]
    print('fronts',len(fr),flush=True)
    R=collections.Counter(); E={}
    with Pool(4) as p:
        for r,e in p.imap_unordered(w.job,fr,chunksize=200):
            R.update(r)
            for k,v in e.items(): E.setdefault(k,v)
    for k,v in sorted(R.items(),key=str): print(k,v,E.get(k,''))
