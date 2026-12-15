import collections
from multiprocessing import Pool
import cert
from period import leaves
def job(h):
    R=collections.Counter(); bad=[]
    for ws,v in leaves(2,h):
        res=[cert.traj2(2+t,h,ws) for t in range(5)]
        if any(r[0]!=v for r in res): R['verdict_change']+=1; bad.append(ws); continue
        a=cert.affine_ok([r[1] for r in res[1:]])
        R[a]+=1
        if a!='ok': bad.append((ws,a))
    return h,dict(R),bad[:3]
if __name__=='__main__':
    with Pool(4) as p:
        for r in p.imap_unordered(job,range(10)): print(r,flush=True)
