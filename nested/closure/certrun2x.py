import os
T0=int(os.environ.get('T0','2'))
import sys,collections,itertools
from multiprocessing import Pool
import cert
from period import leaves
def isbig(t): return (t[0]=='W' and 8<=t[1]<=10) or (t[0]=='X' and 1<=t[1]<=3) or (t[0]=='R' and 3<=t[1]<=5)
def toobig(t): return (t[0]=='W' and t[1]>10) or (t[0]=='R' and t[1]>5)
import a2tree5 as _a
def grid(j,h,ws,axes,n=6):
    res={}
    for g in itertools.product(range(n),repeat=len(axes)):
        w2=list(ws); hh=h
        for (kind,i),tt in zip(axes,g):
            if kind=='tok': w2[i]=(ws[i][0],ws[i][1]+3*tt)
            else: hh=h+3*tt
        res[g]=cert.traj2(j,hh,tuple(w2))
    return res
def lines_ok(res,axes):
    for ax in range(len(axes)):
        for other in itertools.product(range(0,6),repeat=len(axes)-1):
            line=[]
            for t in range(T0,T0+4):
                g=list(other); g.insert(ax,t); line.append(res[tuple(g)][1])
            a=cert.affine_ok(line)
            if a!='ok': return a
    return 'ok'
def expand(j,h,ws,axes,depth):
    # a family whose larger members need more look-ahead: branch on the next token, as the tree would
    if depth>=3: return 'depth'
    nx=sum(1 for t in ws if t[0]=='X'); last2=ws[-2:]
    for t in _a.NS+[('R',k) for k in range(3,11)]:
        if t[0]=='X' and nx>=1: continue
        if t==('W',2) and (last2==(('W',2),('W',2)) or (ws and ws[-1][0]=='R')): continue
        if t[0]=='R' and ws and (ws[-1]==('W',2) or ws[-1][0]=='R'): continue
        c=ws+(t,); res=grid(j,h,c,axes)
        vs=set(r[0] for r in res.values())
        if vs<={'ok'}:
            a=lines_ok(res,axes)
            if a!='ok': return 'child_'+a
        elif vs<={'ok','need'}:
            e=expand(j,h,c,axes,depth+1)
            if e!='ok': return e
        else: return 'child_verdict_'+'_'.join(sorted(vs))
    return 'ok'
def job(jh):
    j,h=jh[:2]; si,sn=(jh[2],jh[3]) if len(jh)>2 else (0,1); R=collections.Counter(); bad=[]
    for li,(ws,v) in enumerate(leaves(j,h)):
        if li%sn!=si: continue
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
        if any(r[0]!=v for r in res.values()):
            if v=='ok' and all(r[0] in ('ok','need') for r in res.values()):
                e=expand(j,h,ws,axes,0)
                R['expanded_'+e]+=1
                if e!='ok': bad.append((ws,'expand',e))
            else: R['verdict_change']+=1; bad.append((ws,'verdict',[r[0] for r in res.values()][:6]))
            continue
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
    jobs=[tuple(map(int,x.split(","))) for x in os.environ["JOBS"].split(";")] if os.environ.get("JOBS") else [(j,h,i,4) for j in (0,1,2) for h in range(0,6) for i in range(4)]
    with Pool(4) as p:
        for r in p.imap_unordered(job,jobs): print(r,flush=True)
