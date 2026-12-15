# fcexact with 0..3 continuation words (sizes 1..13): checks that a 3rd word never changes the closure.
import itertools,sys
import frontclose as fc
fc.K=4
K3=int(sys.argv[1]) if len(sys.argv)>1 else 3
NMAX=int(sys.argv[2]) if len(sys.argv)>2 else 13
fc.CONT=[''.join(fc.W(n) for n in ws)+fc.W(1) for k in range(K3+1) for ws in itertools.product(range(1,NMAX+1),repeat=k)]
import fcexact
fcexact.fc.CONT=fc.CONT
if __name__=='__main__':
    import runpy
    import collections,pickle
    from multiprocessing import Pool
    R=collections.Counter(); NEW=collections.Counter(); E={}
    with Pool(4) as p:
        for f,nf,r,e in p.imap_unordered(fcexact.job,sorted(fcexact.seen),chunksize=1):
            R.update(r); NEW.update(nf)
            for k,v in e.items(): E.setdefault(k,v)
    print('conts',len(fc.CONT)); print(dict(R)); print('NEW',len(NEW),sorted(NEW)[:20])
    for k,v in E.items(): print(k,v)
