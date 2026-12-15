import os
T0=int(os.environ.get('T0','2'))
import sys,collections,itertools
from multiprocessing import Pool
import cert
from period import leaves
def isbig(t): return (t[0]=='W' and 8<=t[1]<=10) or (t[0]=='X' and 1<=t[1]<=3) or (t[0]=='R' and 3<=t[1]<=5)
def toobig(t): return (t[0]=='W' and t[1]>10) or (t[0]=='R' and t[1]>5)
def job(jh):
    j,h=jh; R=collections.Counter(); bad=[]
    for ws,v in leaves(j,h):
        if any(toobig(t) for t in ws): continue
        idx=[i for i,t in enumerate(ws) if isbig(t)]
        axes=[('tok',i) for i in idx]+([('h',None)] if 3<=h<=5 else [])
        if not axes: continue
        if len(axes)>2: R['skip>2']+=1; continue
        res={}
        for g in itertools.product(range(6),repeat=len(axes)):
            w2=list(ws); hh=h
            for (kind,i),tt in zip(axes,g):
                if kind=='tok': w2[i]=(ws[i][0],ws[i][1]+3*tt)
                else: hh=h+3*tt
            res[g]=cert.traj2(j,hh,tuple(w2))
        if any(r[0]!=v for r in res.values()): R['verdict_change']+=1; bad.append((ws,'verdict',[r[0] for r in res.values()][:6])); continue
        ok=True
        for ax in range(len(axes)):
            for other in itertools.product(range(0,6),repeat=len(axes)-1):
                line=[]
                for t in range(T0,T0+4):
                    g=list(other); g.insert(ax,t); line.append(res[tuple(g)][1])
                a=cert.affine_ok(line)
                if a!='ok': ok=False; R[('fail',axes[ax][0] if axes[ax][0]=='h' else ws[axes[ax][1]][0],a)]+=1; bad.append((ws,axes[ax],a)); break
            if not ok: break
        if ok: R['cert_ok']+=1
        R[('axes',len(axes))]+=1
    return j,h,dict(R),bad[:3]
if __name__=='__main__':
    jobs=[(j,h) for j in (0,1,2) for h in range(0,6)]
    with Pool(4) as p:
        for r in p.imap_unordered(job,jobs): print(r,flush=True)
