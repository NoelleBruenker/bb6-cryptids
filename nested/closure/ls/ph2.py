import sys,collections
from ph import *
if __name__=='__main__':
    NJ=int(sys.argv[1]); s0=int(sys.argv[3]); sys.argv=[sys.argv[0],'0','0',sys.argv[2]]
    P=[]
    with Pool(4) as p:
        for o in p.imap_unordered(job,range(s0,s0+NJ),chunksize=8): P+=o
    C=collections.Counter(); odd=[]
    for p in P:
        n=p['end'][1]; xs=[t[0] for t in p['tr'] if t[1]=='X']
        C[('phases',)]+=1
        for x in xs:
            C[('X_vs_nest_parity_same', (x-n)%2==0)]+=1
            if (x-n)%2==0 and len(odd)<5: odd.append((p['seed'],x,n,p['ds'][:8],p['T'][:5]))
        C[('fronts kinds',tuple(sorted(set(t[1][:2] for t in p['tr']))))]+=1
    for k,v in sorted(C.items(),key=str): print(v,k)
    for o in odd: print(o)
