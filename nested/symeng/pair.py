# Coupled closure: pairs (head, tape node). Tape nodes/edges from prod.py's tape graph (built lazily).
import sys, collections
ARGS=sys.argv[:]
sys.argv=['prod.py','5000','99',ARGS[2] if len(ARGS)>2 else '3','1','A']
src=open('/home/claude/w/se/prod.py').read().replace('\nmain()','\n')
exec(compile(src,'prod','exec'))
MAXP=int(ARGS[1]) if len(ARGS)>1 else 200000
pairs={}; porder=[]; ptodo=collections.deque(); pfails=[]; wins=set(); wcount=[0,0]
def padd(h,ti):
    key=(h,ti)
    if key in pairs: return
    pairs[key]=len(porder); porder.append(key); ptodo.append(key)
def hk(r,dig): return hcanon(r,dig)
def ensure_tape(ti):
    while ti not in tedges:
        tape_explore()
def from_state(s):
    # s: full state with H digits (window exit) or explicit
    h=hk(s[1],s[2]); ti=tadd((s[0],s[3],s[4]),has_even(s[2])); padd(h,ti)
def run_window(h,ti):
    if (h,ti) in wins: return
    wins.add((h,ti)); wcount[0]+=1
    tkey=torder[ti]
    st=('C',h[0],h[1],tkey[1],tkey[2])
    res=cstep_H(st)
    if res[0]!='ok': pfails.append(('nestreq',h,tkey,res)); return
    starts=[o for o in res[1] if o[0]=='Yg']
    se.step=step_win
    nodes,order,edges,fails,nests,left=se.explore2(starts,maxn=5000)
    se.step=_old_step
    wcount[1]+=len(order)
    if left: pfails.append(('winleft',h,tkey,left))
    for f in fails: pfails.append(('win',h,tkey,f))
    for s in order:
        if s[2][0]=='E' and s[2][2] in ('H','He'):
            f=foldS((s[0],None,('O',99),s[3],s[4]))
            hh=hk(s[1],s[2]); ti2=tadd((f[0],f[3],f[4]),has_even(s[2])); padd(hh,ti2)
def head_outs(h,e,tkey):
    if e[0]=='C':
        r,dig=h
        if dig[2]=='He': return [(r,('E',dig[1],'H',dig[3]))],False
        st=('C',r,dig,tkey[1],tkey[2])
        res=cstep_H(st)
        if res[0] in ('split','splitm'):
            return [('SPLIT',[(x[1],x[2]) for x in expand(('C',r,dig,(),None),res)])],False
        if res[0]!='ok': return [('FAIL',res)],False
        out=[]; nest=False
        for o in res[1]:
            if o[0]=='Yg': nest=True; continue
            out.append((o[1],o[2]))
        return out,nest
    outs=head_apply(h,e)
    if any(o is None for o in outs):
        # split last run var
        rr=dnorm(h[1][1]); v,c=rr[-1]
        x=c if not isconst(c) and c[0]<1 else v
        t=x[1][0][0]; st=('C',h[0],h[1],(),None)
        return [('SPLIT',[ (lambda s2:(s2[1],s2[2]))(ssubst(st,{t:sub})) for sub in (A(0,()),A(1,((t,1),)))])],False
    return outs,False
def main():
    start=('Yg',(3,()),('E',(((0,()),(5,())),),None,0),(L_('0100010100010100010100010100010100010'),),None)
    se.step=step_win
    nodes,order,edges,fails,nests,left=se.explore2([start],maxn=5000)
    se.step=_old_step
    for s in order:
        if s[2][0]=='E' and s[2][2] in ('H','He'): from_state(s)
    n=0
    while ptodo:
        n+=1
        if n%5000==0: print('pairs',len(porder),'todo',len(ptodo),'tapes',len(torder),'windows',wcount,'fails',len(pfails),flush=True)
        if len(porder)>MAXP: print('PAIR CAP'); break
        h,ti=ptodo.popleft()
        ensure_tape(ti)
        ed=tedges[ti]; tkey=torder[ti]
        if ed[0]=='fail': pfails.append(('tape',h,tkey)); continue
        if ed[0]!='ok':
            for c in ed[2]: padd(h,c)
            continue
        e=ed[1]
        outs,nest=head_outs(h,e,tkey)
        if nest: run_window(h,ti)
        for o in outs:
            if o[0]=='SPLIT':
                for (r2,d2) in o[1]: padd(hk(r2,d2),ti)
                continue
            if o[0]=='FAIL': pfails.append(('head',h,tkey,o[1])); continue
            if o[0]=='REQ':
                res=o[1]
                if res[0] in ('split','splitm'):
                    for x in expand(('C',h[0],h[1],(),None),res): padd(hk(x[1],x[2]),ti)
                else: pfails.append(('headreq',h,tkey,res))
                continue
            h2=hk(o[0],o[1])
            for c in ed[2]: padd(h2,c)
    print('DONE pairs',len(porder),'todo',len(ptodo),'tapes',len(torder),'windows',wcount,'fails',len(pfails))
    cc=collections.Counter(f[0] for f in pfails); print(cc)
    for kind in cc:
        for f in [f for f in pfails if f[0]==kind][:3]:
            print('FAIL',kind,show(('C',f[1][0],f[1][1],(),None)),'|',show((f[2][0],None,('O',99),f[2][1],f[2][2])),f[3:] if len(f)>3 else '')
main()
