import sys,collections
from multiprocessing import Pool
sys.argv=['x','12','4','10','1','14']
import a2tree4 as a, full
W=lambda n:'00'+'10'*n
orig=full.fstep
CNT=collections.Counter()
def hooked(st):
    if st[0]=='C' and len(st[2])<=2 and st[2] and st[2][-1]%2==0 and st[3].startswith(W(3)+'00'):
        CNT[(tuple(st[2]) if max(st[2])<6 else ('big',len(st[2]),st[2][-1]), st[3][8:14])]+=1
    if st[0]=='C' and len(st[2])<=2: CNT[('tinyC',len(st[2]), 'allodd' if all(d%2 for d in st[2]) else 'mixed')]+=1
    return orig(st)
a.fstep=hooked
def job(jh):
    CNT.clear(); a.solve(jh); return dict(CNT)
if __name__=='__main__':
    T=collections.Counter()
    with Pool(4) as p:
        for c in p.imap_unordered(job,[(j,h) for j in (0,1) for h in range(10)]): T.update(c)
    for k,v in sorted(T.items(),key=str): print(k,v)
