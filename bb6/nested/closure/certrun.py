import sys,collections,itertools
from multiprocessing import Pool
import cert
from period import leaves
def big(t): return (t[0]=='W' and t[1]>=8 and t[1]<=10) or (t[0]=='X' and 2<=t[1]<=4)
def job(jh):
    j,h=jh; R=collections.Counter(); bad=[]
    for ws,v in leaves(j,h):
        idx=[i for i,t in enumerate(ws) if big(t)]
        if any((t[0]=='W' and t[1]>10) or (t[0]=='X' and t[1]>4) for t in ws): continue  # covered by smaller rep
        if not idx: continue
        R[('nbig',len(idx))]+=1
        if len(idx)>2: R['skip3']+=1; continue
        grids=list(itertools.product(range(5),repeat=len(idx)))
        res={}
        for g in grids:
            w2=list(ws)
            for i,tt in zip(idx,g): w2[i]=(ws[i][0],ws[i][1]+3*tt)
            res[g]=cert.traj(j,h,tuple(w2))
        if any(r[0]!=v for r in res.values()): R['verdict_change']+=1; bad.append((ws,'verdict')); continue
        # affine along each axis line (others fixed at each value): check rows
        ok=True
        for ax in range(len(idx)):
            for other in itertools.product(range(1,5),repeat=len(idx)-1):
                line=[]
                for t in range(1,5):
                    g=list(other); g.insert(ax,t); line.append(res[tuple(g)][1])
                a=cert.affine_ok(line)
                if a!='ok': ok=False; R[('fail',a)]+=1; bad.append((ws,ax,a)); break
            if not ok: break
        if ok: R['cert_ok']+=1
    return j,h,dict(R),bad[:3]
if __name__=='__main__':
    jobs=[(j,h) for j in (0,1,2) for h in range(0,6)]
    with Pool(4) as p:
        for r in p.imap_unordered(job,jobs): print(r,flush=True)
