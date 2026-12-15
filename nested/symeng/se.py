# Symbolic engine (Python reference) for the M1 closed set.  Mirrors the Lean specs (SymRules / SymRules2) and C rules.
import json, itertools, collections
W6=(1,0,1,0,1,0); W2W=(0,0,1,0,1,0)
# ---------- affine ----------
def A(c0, d=()):  # d: iterable of (var, coef)
    m={}
    for v,c in d:
        if c: m[v]=m.get(v,0)+c
    return (c0, tuple(sorted((v,c) for v,c in m.items() if c)))
def Aadd(a,b): return A(a[0]+b[0], a[1]+b[1])
def Aconst(n): return (n,())
def isconst(a): return not a[1]
def Asub_c(a,k):
    assert a[0]>=k; return (a[0]-k,a[1])
def Ascale(a,k): return (a[0]*k, tuple((v,c*k) for v,c in a[1]))
def Asubst(a,sig):  # sig: var -> aff
    r=Aconst(a[0])
    for v,c in a[1]:
        r=Aadd(r, Ascale(sig.get(v,(0,((v,1),))),c))
    return r
def Avars(a): return [v for v,c in a[1]]
# ---------- segments ----------
def root(w):
    for d in range(1,len(w)+1):
        if len(w)%d==0 and w[:d]*(len(w)//d)==w: return w[:d]

def norm(segs, blank):
    s=[]
    for g in segs:
        if g[0]=='R':
            e,w=g[1],g[2]
            if isconst(e): g=('L', w*e[0])
        if g[0]=='L' and not g[1]: continue
        s.append(g)
    ch=True
    while ch:
        ch=False; out=[]
        for g in s:
            if out and out[-1][0]=='L' and g[0]=='L': out[-1]=('L',out[-1][1]+g[1]); ch=True; continue
            if out and out[-1][0]=='R' and g[0]=='R' and out[-1][2]==g[2]: out[-1]=('R',Aadd(out[-1][1],g[1]),g[2]); ch=True; continue
            if out and out[-1][0]=='L' and g[0]=='R':
                w=g[2]; v=out[-1][1]; rt=root(w); i=0
                while len(v)-i>=len(rt) and v[len(v)-i-len(rt):len(v)-i]==rt: i+=len(rt)
                if i:
                    out[-1]=('L',v[:len(v)-i]); out.append(g); out.append(('L',v[len(v)-i:])); ch=True; continue
            if out and out[-1][0]=='R' and g[0]=='L':
                w=out[-1][2]; v=g[1]
                if v[:len(w)]==w:
                    out[-1]=('R',Aadd(out[-1][1],Aconst(1)),w); g=('L',v[len(w):]); ch=True
            out.append(g)
        out=[g for g in out if not (g[0]=='L' and not g[1])]
        if blank:
            while out and ((out[-1][0]=='L' and not any(out[-1][1])) or (out[-1][0]=='R' and not any(out[-1][2]))): out.pop(); ch=True
            if out and out[-1][0]=='L' and out[-1][1][-1]==0:
                v=out[-1][1]; i=len(v)
                while i and v[i-1]==0: i-=1
                out[-1]=('L',v[:i]); ch=True
            out=[g for g in out if not (g[0]=='L' and not g[1])]
        s=out
    return tuple(s)
def segvars(segs):
    r=[]
    for g in segs:
        if g[0]=='R': r+=Avars(g[1])
    return r
# ---------- state ----------
# state = (kind, r, dig, segs, tail);  r None = any (r%3==0, r>=3), else aff;  dig ('O',m) or ('E', runs) runs=((val,cnt),...)
def svars(st):
    k,r,dig,segs,tail=st; vs=[]
    if r is not None: vs+=Avars(r)
    if dig[0]=='E':
        for v,c in dig[1]: vs+=Avars(v)+Avars(c)
    vs+=segvars(segs)
    seen=[]; [seen.append(v) for v in vs if v not in seen]; return seen
def ssubst(st,sig):
    k,r,dig,segs,tail=st
    r2=None if r is None else Asubst(r,sig)
    if dig[0]=='E': dig=('E',tuple((Asubst(v,sig),Asubst(c,sig)) for v,c in dig[1]),dig[2],dig[3])
    segs=tuple(('R',Asubst(g[1],sig),g[2]) if g[0]=='R' else g for g in segs)
    return (k,r2,dig,segs,tail)
def dnorm(runs):
    out=[]
    for v,c in runs:
        if c==(0,()): continue
        if out and out[-1][0]==v: out[-1]=(v,Aadd(out[-1][1],c)); continue
        out.append((v,c))
    return tuple(out)
KEEP=8; MCAP=3; HMODE=True; WINH=False; HKEEP=99; COARSE=False
def phi_lb(runs):
    ln=sum(c[0] for v,c in runs)
    i=len(runs)
    while i and runs[i-1][0]==(1,()): i-=1
    if i==0: dc=0
    else:
        v,c=runs[i-1]
        if c[0]>=1 and v==(0,()): dc=1
        elif c[0]>=1 and v[0]>=1: dc=0
        else: dc=1
    return ln-dc
def canon(st):
    k,r,dig,segs,tail=st
    segs=norm(segs, tail is None)
    if dig[0]=='E':
        runs=dnorm(dig[1]); pf=dig[2]
        if pf is None and len(runs)>KEEP and not HMODE:
            pf='P'; runs=runs[len(runs)-KEEP:]
        if pf=='H' and len(runs)>HKEEP: runs=runs[:HKEEP]
        if pf=='H' and COARSE:
            fv=[1000]
            def cz(a,kind):
                if not isconst(a): return a
                n=a[0]
                if kind=='val':
                    if n<=1: return a
                    fv[0]+=1; return (2+(n%2),((fv[0],2),))
                if kind=='cnt':
                    if n<=1: return a
                    fv[0]+=1; return (2,((fv[0],1),))
                return a
            runs=tuple((cz(v,'val'),cz(c,'cnt')) for v,c in runs)
            if r is not None and isconst(r) and r[0]>=6:
                fv[0]+=1; r=(6+3*(r[0]%2),((fv[0],6),))
        m=dig[3]
        if pf is None: m=max(m,phi_lb(runs))
        if pf=='H': m=max(m,sum(c[0] for v,c in runs)-1)
        dig=('E',runs,pf,min(m,MCAP))
    st=(k,r,dig,segs,tail)
    vs=svars(st)
    return ssubst(st,{v:A(0,((i,1),)) for i,v in enumerate(vs)}) if vs!=list(range(len(vs))) else st
def fresh(st): return max(svars(st),default=-1)+1
# ---------- matcher (mirrors Lean smatch / sgreedy) ----------
def sgreedy(w, segs):
    cnt=Aconst(0); segs=list(segs)
    while segs:
        g=segs[0]
        if g[0]=='R':
            if g[2]==w: cnt=Aadd(cnt,g[1]); segs.pop(0); continue
            break
        v=g[1]
        if not v: segs.pop(0); continue
        if w and v[:len(w)]==w: cnt=Aadd(cnt,Aconst(1)); segs[0]=('L',v[len(w):]); continue
        break
    return cnt, segs
def smatch(ps, segs, tail):
    segs=list(segs); counts=[]
    ps=list(ps)
    while ps:
        p=ps[0]
        if p[0]=='b':
            x=p[1]
            if not segs:
                if tail is None:
                    if x: return ('fail',)
                    ps.pop(0); continue
                return ('unfold',)
            g=segs[0]
            if g[0]=='L':
                if not g[1]: segs.pop(0); continue
                if g[1][0]!=x: return ('fail',)
                segs[0]=('L',g[1][1:]); ps.pop(0); continue
            e,w=g[1],g[2]
            if e[0]>=1: segs[0:1]=[('L',w),('R',(e[0]-1,e[1]),w)]; continue
            if isconst(e): segs.pop(0); continue
            return ('split',e[1][0][0])
        else:
            c,segs=sgreedy(p[1],segs); counts.append(c); ps.pop(0)
    return ('ok',counts,tuple(segs))
def pat(spec):
    out=[]
    for x in spec:
        if x=='W': out.append(('r',W6))
        elif x=='W2': out.append(('r',W2W))
        else: out+=[('b',int(c)) for c in x]
    return out
SP=json.load(open('/home/claude/w/se/specs.json'))
WS=[dict(name=n,src=s,ps=pat(sp),off=o,dst=d,dig=[tuple(x) for x in dg],pre=tuple(int(c) for c in pre),blankR=b) for n,s,sp,o,d,dg,pre,b in SP['W']]
WS.append(dict(name='pC',src='P',ps=[],off=None,dst='C',dig=[],pre=(0,0,1,0),blankR=True))
DS=[dict(name=n,src=s,ps=[('b',int(c)) for c in bits],li=li,lo=lo,ext=tuple(ext),dst=d,pre=tuple(int(c) for c in pre),blankR=b) for n,s,bits,li,lo,ext,d,pre,b in SP['D']]
SRCK={'pc':'PC','aw':'Aw'}
for nm_,bits_,li_,lo_,ext_ in [('e1','001001',0,0,(0,)),('e2','0010101',0,0,(0,)),('e3','101001',1,0,(0,0))]:
    DS.append(dict(name=nm_,src='pc',ps=[('b',int(c)) for c in bits_],li=li_,lo=lo_,ext=ext_,dst='C',pre=(0,0,1),blankR=True))
# ---------- grammar ----------
def R_(u,w,c=0): return ('R',A(c,((u,1),)),w)
def L_(s): return ('L',tuple(int(c) for c in s))
# production: (segs over local vars 0.., next tag or None)
G={}
def setG(g): G.clear(); G.update(g)
def instantiate(prod, base):
    segs,nxt=prod
    sig={}
    for v in segvars(segs):
        if v not in sig: sig[v]=A(0,((base+len(sig),1),))
    return tuple(('R',Asubst(g[1],sig),g[2]) if g[0]=='R' else g for g in segs), nxt
# ---------- step ----------
def apply_wspec(sp, st):
    k,r,dig,segs,tail=st
    if SRCK.get(sp['src'],sp['src'])!=k: return ('fail',)
    m=smatch(sp['ps'],segs,tail)
    if m[0]!='ok': return m
    cnts,rest=m[1],m[2]
    kk=None
    if sp['off'] is not None:
        c=cnts[0]
        if c[0]<sp['off']:
            if isconst(c): return ('fail',)
            return ('split',c[1][0][0])
        kk=Asub_c(c,sp['off'])
    if sp['blankR']:
        rest=norm(rest,tail is None)
        if rest: return ('fail',)
        if tail is not None: return ('unfold',)
        segs2=(('L',sp['pre']),); tail2=None
    else:
        segs2=(('L',sp['pre']),)+tuple(rest); tail2=tail
    if dig[0]=='O': dig2=dig
    else:
        add=[]
        for v,a,b in sp['dig']:
            cnt=Aadd(Ascale(kk,a),Aconst(b)) if kk is not None else Aconst(b)
            add.append((Aconst(v),cnt))
        lb=sum(c[0] for v,c in add)
        dig2=('E',dig[1]+(tuple(add) if dig[2]!='H' else ()),dig[2],dig[3]+max(0,lb-1))
    return ('ok',[(sp['dst'],r,dig2,segs2,tail2)],sp['name'])
def apply_dspec(sp, st):
    k,r,dig,segs,tail=st
    if SRCK.get(sp['src'],sp['src'])!=k: return ('fail',)
    m=smatch(sp['ps'],segs,tail)
    if m[0]!='ok': return m
    rest=m[2]
    if sp['blankR']:
        rest=norm(rest,tail is None)
        if rest: return ('fail',)
        if tail is not None: return ('unfold',)
        segs2=(('L',sp['pre']),); tail2=None
    else: segs2=(('L',sp['pre']),)+tuple(rest); tail2=tail
    if dig[0]=='O':
        mm=dig[1]
        if sp['lo']<sp['li'] and not sp['ext']: mm-=1
        if mm<1: return ('fail',)
        dig2=('O',mm)
    elif dig[2]=='H':
        mm=dig[3]
        if sp['lo']<sp['li'] and not sp['ext']: mm-=1
        if mm<0: mm=0
        if mm<1 and not dnorm(dig[1]): return ('fail','m<1 and empty head')
        outs=[(sp['dst'],r,('E',dig[1],'H',mm),segs2,tail2)]
        runs=dnorm(dig[1])
        if runs:
            v,c=runs[-1]
            if c[0]<1: return ('split',c[1][0][0])
            if v[0]>=sp['li']:
                d2=('E',runs[:-1]+((v,Asub_c(c,1)),(Aadd(Asub_c(v,sp['li']),Aconst(sp['lo'])),Aconst(1)))+tuple((Aconst(e),Aconst(1)) for e in sp['ext']),'H',mm)
                outs.append((sp['dst'],r,d2,segs2,tail2))
            elif not isconst(v): return ('split',v[1][0][0])
        return ('ok',outs,sp['name']+'H')
    else:
        runs=dnorm(dig[1])
        if not runs: return ('fail','dspec empty explicit')
        v,c=runs[-1]
        if c[0]<1:
            return ('split',c[1][0][0])
        if v[0]<sp['li']:
            if isconst(v): return ('fail',)
            return ('split',v[1][0][0])
        mm=dig[3]
        if sp['lo']<sp['li'] and not sp['ext']: mm-=1
        dig2=('E',runs[:-1]+((v,Asub_c(c,1)),(Aadd(Asub_c(v,sp['li']),Aconst(sp['lo'])),Aconst(1)))+tuple((Aconst(e),Aconst(1)) for e in sp['ext']),dig[2],max(mm,0))
    return ('ok',[(sp['dst'],r,dig2,segs2,tail2)],sp['name'])
NESTS=[]
def step(st):
    k,r,dig,segs,tail=st
    if k=='C':
        if dig[0]=='O':
            assert r is None
            return ('ok',[('PC',None,dig,segs,tail)],'Copq'), ('nest',st)
        if dig[2]=='H': return cstep_H(st), None
        return cstep_exp(st), None
    for nm,flt in ORDER:
        sp=SPN[nm]
        st2=st
        if k=='Aw' and sp['src']=='pc':
            dig2=dig if (dig[0]=='O' or dig[2]=='H') else ('E',dig[1]+((Aconst(1),Aconst(1)),),dig[2],dig[3])
            st2=('PC',r,dig2,segs,tail)
        res=(apply_wspec if 'off' in sp else apply_dspec)(sp,st2)
        if res[0]=='fail': continue
        if res[0]=='ok' and flt:
            o=res[1][0]
            m=smatch([('b',1),('b',0)],o[3],o[4])
            if m[0]=='ok': continue
            if m[0]!='fail': return m, None
        if res[0]=='ok' and st2 is not st: res=(res[0],res[1],res[2]+'@aw')
        return res, None
    return ('fail','no rule'), None
def expand(st, res):
    """split / unfold children"""
    if res[0]=='split':
        v=res[1]
        return [ssubst(st,{v:Aconst(0)}), ssubst(st,{v:A(1,((v,1),))})]
    if res[0]=='splitm':
        v,md=res[1],res[2]
        return [ssubst(st,{v:A(i,((v,md),))}) for i in range(md)]
    if res[0]=='unfold':
        k,r,dig,segs,tail=st; out=[]
        for prod in G[tail]:
            ps,nx=instantiate(prod,fresh(st))
            out.append((k,r,dig,segs+ps,nx))
        return out
    raise ValueError(res)
def cstep_exp(st): return ('fail','cstep_exp todo')
# ---------- folding ----------
def match_suffix(pseg, segs):
    segs=list(segs); sig={}
    for p in reversed(pseg):
        if p[0]=='L':
            need=list(p[1])
            while need:
                if not segs: return None
                g=segs[-1]
                if g[0]=='R':
                    e,w=g[1],g[2]
                    if e[0]>=1: segs[-1:]=[('R',(e[0]-1,e[1]),w),('L',w)]; continue
                    if isconst(e): segs.pop(); continue
                    return None
                v=list(g[1])
                if not v: segs.pop(); continue
                n=min(len(v),len(need))
                if v[len(v)-n:]!=need[len(need)-n:]: return None
                need=need[:len(need)-n]; v=v[:len(v)-n]
                segs[-1]=('L',tuple(v))
                if not v: segs.pop()
        else:
            e,w=p[1],p[2]
            assert len(e[1])==1 and e[1][0][1]==1
            u=e[1][0][0]; c=e[0]
            tot=Aconst(0)
            while True:
                if segs and segs[-1][0]=='L' and not segs[-1][1]: segs.pop(); continue
                if segs and segs[-1][0]=='R' and segs[-1][2]==w: tot=Aadd(tot,segs[-1][1]); segs.pop(); continue
                if segs and segs[-1][0]=='L' and len(segs[-1][1])>=len(w) and segs[-1][1][-len(w):]==w:
                    tot=Aadd(tot,Aconst(1)); segs[-1]=('L',segs[-1][1][:-len(w)]); continue
                break
            if tot[0]<c: return None
            sig[u]=Asub_c(tot,c)
    return tuple(segs),sig
def fold(st):
    k,r,dig,segs,tail=st
    ch=True
    while ch:
        ch=False
        for tag,prods in G.items():
            if not (tag==tail or tail is None): continue
            for ps,nx in prods:
                if nx!=tail: continue
                m=match_suffix(ps,segs)
                if m is None: continue
                segs=norm(m[0],False); tail=tag; ch=True; break
            if ch: break
    return canon((k,r,dig,segs,tail))
# ---------- driver ----------
FOLD=lambda s:s
WINDOWS=False
def explore(starts, maxn=20000, verbose=False):
    nodes={}; order=[]; edges={}; fails=[]; nests=[]
    todo=collections.deque()
    def add(s):
        s=FOLD(canon(s))
        if s not in nodes: nodes[s]=len(order); order.append(s); todo.append(s)
        return nodes[s]
    for s in starts: add(s)
    while todo and len(order)<maxn:
        s=todo.popleft()
        if can_exit(s):
            edges[nodes[s]]=('exit',None,[add(exit_state(s))]); continue
        res,extra=step(s)
        if extra:
            nests.append(s)
            if WINDOWS:
                res=(res[0],res[1]+[window_start(s)],res[2]+'+nest')
        if res[0]=='ok': edges[nodes[s]]=('ok',res[2],[add(x) for x in res[1]])
        elif res[0] in ('split','unfold','splitm'): edges[nodes[s]]=(res[0],res[1:] ,[add(x) for x in expand(s,res)])
        else: fails.append((s,res)); edges[nodes[s]]=('fail',)
    return nodes,order,edges,fails,nests,len(todo)
def show(st):
    k,r,dig,segs,tail=st
    def a(e):
        s=str(e[0]) if e[0] or not e[1] else ''
        for v,c in e[1]: s+=('+' if s else '')+('%d'%c if c!=1 else '')+'t%d'%v
        return s
    def sg(g):
        if g[0]=='L': return ''.join(map(str,g[1]))
        w=''.join(map(str,g[2])); return '(%s)^{%s}'%({'101010':'W','001010':'V'}.get(w,w),a(g[1]))
    d=('Φ≥%d'%dig[1]) if dig[0]=='O' else '['+','.join('%s^%s'%(a(v),a(c)) for v,c in dig[1])+(',*' if dig[2]=='H' else '')+']'+('Φ%d'%dig[3] if dig[2]=='H' else '')
    return '%s r=%s %s | %s · %s'%(k,'*' if r is None else a(r),d,' '.join(sg(g) for g in segs),tail or 'B')

ORDER=[(n,False) for n in 'pC q xwC xw01 xw00 dpC dpY yg00 yg010 yg0'.split()]+[('aW2run',True)]+[(n,False) for n in 'aHw0w aHw0w1 aH1w1 aH1wq1w1 aH1wq1end aH1w0 aH1wq1'.split()]+[('aHw1',True)]+\
 [(n,False) for n in 'aH1w2 aQ aH1end aHalf2'.split()]+[('pW2',True)]+[(n,False) for n in 'pW3 pFend pW1 pH0 pH1'.split()]+[('pH2',True)]+\
 [(n,False) for n in 'pXw pP w5 w8 w1 w3 w4 w6 w7 w9 w10 w13 w14 e1 e2 e3'.split()]
SPN={sp['name']:sp for sp in WS+DS}
# ---------- symbolic C-step on explicit digits ----------
def parity(a):
    """0/1 if decided, else ('split', var) with an odd coefficient"""
    for v,c in a[1]:
        if c%2: return ('split2',v)
    return a[0]%2
def modk(a,k):
    for v,c in a[1]:
        if c%k: return None
    return a[0]%k
def blocks(ks):
    """digits for sum over ks of 0^(2k) ++ [1]; ks = list of (kAff, cnt)"""
    out=[]
    for kk,cnt in ks:
        if kk==(0,()): out.append(((1,()),cnt)); continue
        if isconst(cnt):
            for _ in range(cnt[0]): out+= [((0,()),Ascale(kk,2)),((1,()),(1,()))]
            continue
        return None
    return out
def stepD(E,c,ks):
    b=blocks(ks)
    if b is None: return None
    return list(E)+[(Aadd(c,Aconst(1)),Aconst(1))]+b
def cstep_exp(st):
    k,r,dig,segs,tail=st
    runs=list(dnorm(dig[1])); pf=dig[2]; m=dig[3]
    ks=[]; i=len(runs)
    while True:
        if i==0:
            if pf is not None: return ('fail','scan into P')
            break
        v,c=runs[i-1]
        if c[0]<1:
            return ('split',c[1][0][0])
        p=parity(v)
        if isinstance(p,tuple): return ('splitm',p[1],2)
        if p==1:
            ks.insert(0,(Ascale(Asub_c(v,1),1) if False else ((v[0]-1)//2, tuple((x,y//2) for x,y in v[1])),c)); i-=1; continue
        break
    def mk(kind,r2,newruns,pf2):
        return ('ok',[('PC',r2,('E',tuple(newruns),pf2,m),segs,tail)],kind)
    if i==0:
        # all odd, no prefix
        if r is None: return ('fail','r any')
        if r==(3,()):
            if not ks: return ('fail','C on empty digits, r=3')
            (k0,c0),rest=ks[0],ks[1:]
            if c0==(1,()): ks2=rest
            else: ks2=[(k0,Asub_c(c0,1))]+rest
            out=stepD([((0,()),Aadd(Ascale(k0,2),Aconst(2)))],Aconst(0),ks2)   # stepD (0^(2k+2)) 0 ks' = 0^(2k+2) [1]...  (E=0^(2k+1), c=0)
            if out is None: return ('fail','block run')
            return mk('carry3',(3,()),out,None)
        m6=modk(r,6)
        if m6 is None: return ('splitm',r[1][0][0],6)
        if m6==3:
            if r[0]<9: return ('split',r[1][0][0]) if r[1] else ('fail','r<9')
            q=((r[0]-9)//6, tuple((x,y//6) for x,y in r[1]))
            out=stepD([((0,()),Aadd(Ascale(q,2),Aconst(3)))],Aconst(0),ks)
            if out is None: return ('fail','block run')
            return mk('carry9',(3,()),out,None)
        if m6!=0: return ('fail','r%%6=%d'%m6)
        if r[0]<6: return ('split',r[1][0][0]) if r[1] else ('fail','r<6')
        j=((r[0]-6)//6, tuple((x,y//6) for x,y in r[1]))
        words=[]
        for kk,cnt in ks:
            if kk==(0,()): words.append(('R',cnt,W2W)); continue
            if isconst(cnt):
                for _ in range(cnt[0]): words+=[L_('00'),('R',kk,W6),L_('1010')]
                continue
            return ('fail','nest block run')
        T2=norm(tuple(words)+tuple(segs),tail is None)
        mm=smatch([('b',0),('b',0),('b',1)],T2,tail)
        if mm[0]=='split': return mm
        if mm[0]!='ok': return ('fail','nest 001 %s'%(mm,))
        return ('ok',[('Yg',(3,()),('E',(((0,()),Aadd(Ascale(j,2),Aconst(1))),),None,0),mm[2],tail)],'wnest')
    v,c=runs[i-1]
    b=v; pre=runs[:i-1]+[(v,Asub_c(c,1))]
    pre=list(dnorm(pre))
    if b==(0,()): bz=True
    elif b[0]>=2: bz=False
    elif b[1]: return ('split',b[1][0][0])
    else: return ('fail','b odd?')
    if not bz:
        q=((b[0]-2)//2, tuple((x,y//2) for x,y in b[1]))
    if not pre:
        if pf is not None: return ('fail','a in P')
        if bz:
            if not ks: newruns=[]
            else:
                (k0,c0),rest=ks[0],ks[1:]
                ks2=rest if c0==(1,()) else [(k0,Asub_c(c0,1))]+rest
                b0=blocks([(k0,(1,()))]); b1=blocks(ks2)
                if b0 is None or b1 is None: return ('fail','block run')
                newruns=b0+b1
            return mk('le0', None if r is None else Aadd(r,Aconst(6)), newruns, None)
        out=stepD([((0,()),Ascale(q,2))],Aconst(0),ks)   # E = 0^(2q+1): stepD E 0 ks = E ++ [1] ++ ...
        if out is None: return ('fail','block run')
        out[0]=((0,()),Aadd(Ascale(q,2),Aconst(1)))
        return mk('le2', None if r is None else Aadd(r,Aconst(3)), out, None)
    a,ca=pre[-1]
    if ca[0]<1: return ('split',ca[1][0][0])
    P=pre[:-1]+[(a,Asub_c(ca,1))]
    if bz:
        out=stepD(P,Aadd(a,Aconst(1)),ks)
    else:
        out=stepD(P+[(Aadd(a,Aconst(1)),Aconst(1)),((0,()),Aadd(Ascale(q,2),Aconst(1)))],Aconst(-1+1),ks)
    if out is None: return ('fail','block run')
    return mk('cin0' if bz else 'cin2', r, out, pf)
# ---------- nests -> windows ----------
WBIG=(L_('00'),R_(0,W6,1),L_('1010'))
VRUN=(R_(0,W2W,1),)
NEST_TAGS={}
def nest_tags(N):
    tl=N[4]
    if tl not in (None,'S') and k_in_S(tl.rstrip("'")): tl='S'
    if tl not in (None,'S'):
        words=False
    else:
        words = parse_words(N[3]) if tl=='S' else k_in_S_base(N[3])
    base=(N[3],tl)
    if base in NEST_TAGS: return NEST_TAGS[base]
    i=len(NEST_TAGS); K=('KW%d' if words else 'KX%d')%i; K2=K+"'"
    G[K]=[(VRUN,K2),(WBIG,K),base]; G[K2]=[(WBIG,K),base]
    NEST_TAGS[base]=K
    return K
GRAMMAR_CHANGED=[False]
def k_in_S_base(segs):
    t=norm(segs,True)
    for ps,nx in G['S']:
        if nx is None:
            m=match_suffix(norm(ps,True),t)
            if m is not None and parse_words(m[0]): return True
    return False
def window_start(N):
    K=nest_tags(N)
    return ('Yg',(3,()),('E',(((0,()),A(1,((0,2),))),),'H' if WINH else None,0),(L_('0'),R_(1,W6,0),L_('10')),K)
def parse_words(segs, tag='S'):
    segs=norm(segs,False)
    if not segs: return True
    for ps,nx in G[tag]:
        if nx!=tag: continue
        m=match_prefix(ps,segs)
        if m is not None and parse_words(m,tag): return True
    return False
def match_prefix(pseg, segs):
    # reverse trick: reverse words
    rv=lambda ss: tuple(('L',g[1][::-1]) if g[0]=='L' else ('R',g[1],g[2][::-1]) for g in reversed(ss))
    m=match_suffix(rv(pseg), rv(segs))
    if m is None: return None
    return rv(m[0])
def s1_legal(segs):
    for mode in (0,1):
        s=''
        for g in segs:
            if g[0]=='L': s+=''.join(map(str,g[1]))
            else:
                w=''.join(map(str,g[2]))
                if mode==0: s+=w*2
                elif g[1][0]>=1: s+=w*g[1][0]
        body=s[7:] if s.startswith('0010110') else s
        if '11' in body[:-1] or (body.endswith('1') and False): return False
        if '11' in body: return False
    return True
def k_in_S(tag):
    return tag.startswith('KW')
def can_exit(st):
    k,r,dig,segs,tail=st
    if dig[0]!='E' or dig[2] is not None or dig[3]<3 or (k!='C' and not EXITANY): return False
    if not (r is None or (modk(r,3)==0 and r[0]>=3)): return False
    if tail is None or tail=='S': return s1_legal(segs)
    if tail.startswith('K') and k_in_S(tail.rstrip("'")): return s1_legal(segs)
    if RELAX and tail.startswith('K'): return s1_legal(segs)
    return False
RELAX=False
def exit_state(st):
    k,r,dig,segs,tail=st
    if HMODE: out=(k,r,('E',dig[1],'H',dig[3]),segs,tail if (tail in (None,'S') or KEEPK) else 'S')
    else: out=('C',None,('O',3),segs,tail if (tail in (None,'S') or KEEPK) else 'S')
    if EXITFOLD and out[4] in (None,'S'): out=foldS(out)
    return out
EXITFOLD=True; EXITANY=True
def foldS(st):
    k,r,dig,segs,tail=st
    segs=norm(segs,tail is None)
    if tail is None:
        for ps,nx in G['S']:
            if nx is None:
                m=match_suffix(norm(ps,True),segs)
                if m is not None: segs=norm(m[0],False); tail='S'; break
        if tail is None: return st
    ch=True
    while ch:
        ch=False
        for ps,nx in G['S']:
            if nx!='S': continue
            m=match_suffix(ps,segs)
            if m is not None and m[0]:
                segs=norm(m[0],False); ch=True; break
    return canon((k,r,dig,segs,tail))
KEEPK=True
# ---------- subsumption with substitution, widening ----------
def st_affs(st):
    k,r,dig,segs,tail=st; out=[]
    if r is not None: out.append(r)
    if dig[0]=='E':
        for v,c in dig[1]: out+=[v,c]
    for g in segs:
        if g[0]=='R': out.append(g[1])
    return out
def aff_kinds(st):
    k,r,dig,segs,tail=st; out=[]
    if r is not None: out.append('r')
    if dig[0]=='E':
        for v,c in dig[1]: out+=['val','cnt']
    for g in segs:
        if g[0]=='R': out.append('rep')
    return out
def st_shape(st):
    k,r,dig,segs,tail=st
    d=('O',dig[1]) if dig[0]=='O' else ('E',len(dig[1]),dig[2])
    sg=tuple(('L',g[1]) if g[0]=='L' else ('R',g[2]) for g in segs)
    return (k,r is None,d,sg,tail)
def solve(pairs):
    """find sigma (B var -> aff over A vars) with b[sigma]==a for all (b,a)"""
    sig={}; pend=list(pairs); prog=True
    while pend and prog:
        prog=False; rest=[]
        for b,a in pend:
            un=[(v,c) for v,c in b[1] if v not in sig]
            if not un:
                if Asubst(b,sig)!=a: return None
                prog=True; continue
            if len(un)>1: rest.append((b,a)); continue
            v,c=un[0]
            known=Asubst((b[0],tuple(x for x in b[1] if x[0]!=v)),sig)
            # a = known + c*sigma(v)
            r0=a[0]-known[0]
            if r0<0 or r0%c: return None
            kd=dict(known[1]); cs=[]
            for x,y in a[1]:
                y2=y-kd.pop(x,0)
                if y2<0 or y2%c: return None
                if y2: cs.append((x,y2//c))
            if any(y for y in kd.values()): return None
            sig[v]=(r0//c,tuple(cs)); prog=True
        pend=rest
    if pend: return None
    return sig
def subsumes(B,A):
    if st_shape(B)!=st_shape(A): return None
    if B[2][0]=='O':
        if B[2][1]>A[2][1]: return None
    elif B[2][3]>A[2][3]: return None
    return solve(list(zip(st_affs(B),st_affs(A))))
def rebuild(st,affs):
    k,r,dig,segs,tail=st; it=iter(affs)
    if r is not None: r=next(it)
    if dig[0]=='E':
        dig=('E',tuple((next(it),next(it)) for _ in dig[1]),dig[2],dig[3])
    segs=tuple(('R',next(it),g[2]) if g[0]=='R' else g for g in segs)
    return (k,r,dig,segs,tail)
Amk=A
def widen(A,A2):
    fv=max(svars(A)+svars(A2),default=-1)+1
    new=[]
    kinds=aff_kinds(A)
    for (a,b),kd in zip(zip(st_affs(A),st_affs(A2)),kinds):
        if a==b: new.append(a); continue
        if a[1]==b[1]:
            md={'val':2,'r':6}.get(kd,1)
            if (b[0]-a[0])%md: return None
            if b[0]<a[0]: new.append(b)
            else: new.append(Amk(a[0],a[1]+((fv,b[0]-a[0]),))); fv+=1
            continue
        # different var parts: try the more general one
        if solve([(a,b)]) is not None: new.append(a)
        elif solve([(b,a)]) is not None: new.append(b)
        else: return None
    W=rebuild(A,new)
    if A[2][0]=='E': W=(W[0],W[1],('E',W[2][1],W[2][2],min(A[2][3],A2[2][3])),W[3],W[4])
    W=canon(W)
    if subsumes(W,A) is None or subsumes(W,A2) is None: return None
    return W
def explore2(starts, maxn=20000, widen_after=2):
    nodes={}; order=[]; edges={}; fails=[]; nests=[]; byshape=collections.defaultdict(list)
    anc={}   # node -> set of 0-step ancestors (incl. itself)
    todo=collections.deque()
    par={}
    def new(s,a0,p=None):
        par[len(order)]=p
        nodes[s]=len(order); order.append(s); todo.append(s); byshape[st_shape(s)].append(nodes[s])
        anc[nodes[s]]=a0|{nodes[s]}
        return nodes[s]
    def add(s,parent=None,zero=False):
        s=canon(s)
        a0=anc[parent] if (zero and parent is not None) else frozenset()
        if s in nodes and nodes[s] not in a0: return nodes[s]
        sh=st_shape(s)
        for i in byshape[sh]:
            if i in a0: continue
            if subsumes(order[i],s) is not None: return i
        if WIDEN and parent is not None:
            j=parent; d=0
            while j is not None and d<WDEPTH:
                if st_shape(order[j])==sh and j not in a0:
                    W=widen(order[j],s)
                    if W is not None:
                        if W in nodes: return nodes[W]
                        return new(W,a0,parent)
                    break
                j=par.get(j); d+=1
        return new(s,a0,parent)
    for s in starts: add(s)
    while todo and len(order)<maxn:
        s=todo.popleft(); i=nodes[s]
        if can_exit(s):
            edges[i]=('exit',None,[add(exit_state(s),i,True)]); continue
        res,extra=step(s)
        if extra:
            nests.append(s)
            if WINDOWS: res=(res[0],res[1]+[window_start(s)],res[2]+'+nest')
        if res[0]=='ok': edges[i]=('ok',res[2],[add(x,i,False) for x in res[1]])
        elif res[0] in ('split','unfold','splitm'): edges[i]=(res[0],res[1:] ,[add(x,i,True) for x in expand(s,res)])
        else: fails.append((s,res)); edges[i]=('fail',)
    return nodes,order,edges,fails,nests,len(todo)
WIDEN=True; WDEPTH=60
# ---------- C-step on head ++ arbitrary rest ----------
def words_of(ks):
    words=[]
    for kk,cnt in ks:
        if kk==(0,()): words.append(('R',cnt,W2W)); continue
        if isconst(cnt):
            for _ in range(cnt[0]): words+=[L_('00'),('R',kk,W6),L_('1010')]
            continue
        return None
    return words
def cstep_H(st):
    k,r,dig,segs,tail=st
    head=list(dnorm(dig[1])); m=dig[3]
    if r is None: return ('fail','H needs r')
    outs=[('PC',r,('E',tuple(head),'H',m),segs,tail)]   # A1
    if head:
        v,c=head[-1]
        if c[0]<1: return ('split',c[1][0][0])
        for inc in (1,2):
            outs.append(('PC',r,('E',tuple(head[:-1])+((v,Asub_c(c,1)),(Aadd(v,Aconst(inc)),Aconst(1))),'H',m),segs,tail))
    # B: head scan with rest all odd
    if not head:
        if r==(3,()): outs.append(('PC',(3,()),('E',(),'H',m),segs,tail)); return ('ok',outs,'CH')
        m6=modk(r,6)
        if m6 is None: return ('splitm',r[1][0][0],6)
        if m6==3:
            if r[0]<9: return ('split',r[1][0][0]) if r[1] else ('fail','r<9')
            q=((r[0]-9)//6, tuple((x,y//6) for x,y in r[1]))
            outs.append(('PC',(3,()),('E',(((0,()),Aadd(Ascale(q,2),Aconst(3))),((1,()),(1,()))),'H',m),segs,tail))
            return ('ok',outs,'CH')
        if r[0]<6: return ('split',r[1][0][0]) if r[1] else ('fail','r<6')
        return nest_H(st,[],outs)
    res=cstep_exp(('C',r,('E',tuple(head),None,m),segs,tail))
    if res[0]!='ok':
        return res
    if res[2]=='wnest':
        ks=[((v[0]-1)//2, tuple((x,y//2) for x,y in v[1])) and (((v[0]-1)//2, tuple((x,y//2) for x,y in v[1])),c) for v,c in head]
        return nest_H(st,ks,outs)
    for o in res[1]:
        outs.append((o[0],o[1],('E',o[2][1],'H',m),o[3],o[4]))
    return ('ok',outs,'CH'+res[2])
def nest_H(st,ks,outs):
    k,r,dig,segs,tail=st
    j=((r[0]-6)//6, tuple((x,y//6) for x,y in r[1]))
    N=('C',None,None,segs,tail)
    K=nest_tags(N)
    dg=('E',(((0,()),Aadd(Ascale(j,2),Aconst(1))),),'H' if WINH else None,0)
    w=words_of(ks)
    if w is None: return ('fail','nest block run')
    firsts=[tuple(w)] if w else [ (VRUN[0],)+(), WBIG ]
    for fw in ([tuple(w)] if w else [None,None]):
        pass
    cands=[]
    if w: cands.append((tuple(w),K))
    else:
        b=fresh(st)
        for prod in G[K]:
            if prod[1] is not None and prod[1].startswith('K'):
                ps,nx=instantiate(prod,b); cands.append((ps,nx))
    for ps,nx in cands:
        T2=norm(tuple(ps),False)
        mm=smatch([('b',0),('b',0),('b',1)],T2,nx)
        if mm[0]=='split': return mm
        if mm[0]!='ok': return ('fail','nestH 001 %s'%(mm,))
        outs.append(('Yg',(3,()),dg,mm[2],nx))
    return ('ok',outs,'CHnest')
