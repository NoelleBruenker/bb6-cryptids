import collections,sys,itertools
from multiprocessing import Pool
import s1walk as w
W=lambda n:'00'+'10'*n
X=lambda j:'0010110'+'10'*j
if __name__=='__main__':
    K=int(sys.argv[1]); NW=int(sys.argv[2]); fronts=set()
    for k in range(0,K+1):
        for ws in itertools.product(range(1,NW+1),repeat=k):
            body=''.join(W(n) for n in ws)+W(1)
            fronts.add(body)
            for j in range(0,5): fronts.add(X(j)+body)
    fronts=sorted(fronts); print('fronts',len(fronts),flush=True)
    R=collections.Counter(); E={}
    with Pool(4) as p:
        for r,e in p.imap_unordered(w.job,fronts,chunksize=64):
            R.update(r)
            for k,v in e.items(): E.setdefault(k,v)
    for k,v in sorted(R.items(),key=str): print(k,v,E.get(k,''))
