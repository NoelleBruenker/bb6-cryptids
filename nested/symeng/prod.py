# Product closure: tape graph (digits ignored) x head graph (digit heads, r), plus explicit windows at nests.
import sys, collections
import se
from se import *
W=lambda u,c: (L_('00'),R_(u,W6,0),L_('10'*c)) if c else (L_('00'),R_(u,W6,1))
XT=lambda c: (L_('0010110'),R_(0,W6,0),L_('10'*c)) if c else (L_('0010110'),R_(0,W6,0))
EXT=sys.argv[5] if len(sys.argv)>5 else 'A'
END=((L_('0010'),),None)
if EXT=='A':
    se.setG({'S':[(W(0,1),'S'),(W(0,0),'S'),(W(0,2),'SA'),END],
             'SA':[(XT(c),'SA') for c in range(3)]+[(W(0,1),'S'),(W(0,0),'S'),(W(0,2),'SA'),END]})
else:
    se.setG({'S':[(W(0,1),'S'),(W(0,2),'S'),(W(0,0),'S'),END]})
def parse_into(segs,tag,tl):
    segs=norm(segs,False)
    if not segs: return tl==tag or (tag=='SA' and tl=='S')
    for ps,nx in G[tag]:
        if nx is None: continue
        m=se.match_prefix(ps,segs)
        if m is not None and parse_into(m,nx,tl): return True
    return False
def wtail(tl):
    if tl and tl.startswith('KW'): return 'S'
    if tl and tl.startswith('KA'): return 'SA'
    return tl
def nest_tags(N):
    tl=wtail(N[4]); segs=N[3]
    if tl in ('S','SA') and parse_into(segs,'S',tl): kind='KW'
    elif tl in ('S','SA') and parse_into(segs,'SA',tl): kind='KA'
    else: kind='KX'
    base=(segs,tl)
    if base in se.NEST_TAGS: return se.NEST_TAGS[base]
    K=kind+'%d'%len(se.NEST_TAGS); K2=K+"'"
    G[K]=[(se.VRUN,K2),(se.WBIG,K),base]; G[K2]=[(se.WBIG,K),base]
    se.NEST_TAGS[base]=K
    return K
se.nest_tags=nest_tags
def can_exit(st):
    k,r,dig,segs,tail=st
    if dig[0]!='E' or dig[2] is not None or dig[3]<3: return False
    if not (r is None or (se.modk(r,3)==0 and r[0]>=3)): return False
    return wtail(tail) in (None,'S','SA') and s1_legal(segs)
def exit_state(st):
    k,r,dig,segs,tail=st
    out=(k,r,('E',dig[1],'H',dig[3]),segs,wtail(tail))
    if out[4] in (None,'S'): out=foldS(out)
    return out
se.can_exit=can_exit; se.exit_state=exit_state
def s1_legal(segs):
    for mode in (0,1):
        s=''
        for g in segs:
            if g[0]=='L': s+=''.join(map(str,g[1]))
            else:
                w=''.join(map(str,g[2]))
                if mode==0: s+=w*2
                elif g[1][0]>=1: s+=w*g[1][0]
        if '11' in s.replace('0010110','0010100'): return False
    return True
se.s1_legal=s1_legal
se.WINDOWS=False; se.HKEEP=int(sys.argv[2]) if len(sys.argv)>2 else 99; se.COARSE=True; se.KEEPK=False; se.WEAKK=True
DUMPW=True
MAXR=int(sys.argv[4]) if len(sys.argv)>4 else 12
MAXN=int(sys.argv[1]) if len(sys.argv)>1 else 20000

# ---------------- tape graph ----------------
tnodes={}; torder=[]; tedges={}; tfails=[]; ttodo=collections.deque()
EFFECTS=set()
def tadd(t,ef=False):
    k,segs,tail=t
    st=canon((k,None,('O',99),segs,wtail(tail)))
    if st[4] in (None,'S'): st=foldS(st)
    key=(st[0],st[3],st[4],ef)
    if key not in tnodes:
        tnodes[key]=len(torder); torder.append(key); ttodo.append(key)
    return tnodes[key]
ANYEVEN=[False]
def effect_of(st,name):
    if name=='Copq': return ('C',)
    aw = name.endswith('@aw'); nm=name.replace('@aw','')
    sp=SPN[nm]
    if 'off' in sp:
        k,r,dig,segs,tail=st
        probe=('PC' if aw else k,None,('E',(),None,0),segs,tail)
        res=apply_wspec(sp,probe)
        runs=((Aconst(1),Aconst(1)),) if aw else ()
        runs+=res[1][0][2][1]
        lb=sum(c[0] for v,c in runs)
        ANYEVEN[0]=any(parity(v)==0 for v,c in runs if c[0]>=1)
        return ('app',even_at_ge1(runs),lb)
    pre=(('app',False,1),) if aw else ()
    return ('dsp',sp['li'],sp['lo'],sp['ext'],aw)
def tape_explore():
    while ttodo:
        key=ttodo.popleft(); i=tnodes[key]
        st=(key[0],None,('O',99),key[1],key[2]); ef=key[3]
        res,_=step(st)
        if res[0]=='ok':
            e=effect_of(st,res[2]); EFFECTS.add(e)
            if e[0]=='C': ef2=False
            elif e[0]=='app': ef2=ef or ANYEVEN[0]
            else: ef2=ef or (0 in e[3])
            succ=[tadd((x[0],x[3],x[4]),ef2) for x in res[1]]
            tedges[i]=('ok',e,succ)
        elif res[0] in ('split','unfold','splitm'):
            tedges[i]=(res[0],None,[tadd((x[0],x[3],x[4]),ef) for x in expand(st,res)])
        else:
            tfails.append((key,res)); tedges[i]=('fail',)

# ---------------- head graph ----------------
hnodes={}; horder=[]; htodo=collections.deque()
HK=int(sys.argv[3]) if len(sys.argv)>3 else 3
def hcanon(r,dig):
    if dig[2] in ('H','He') and len(dnorm(dig[1]))>HK: dig=('E',dnorm(dig[1])[:HK],'H',dig[3])
    st=canon(('C',r,dig,(),None))
    return (st[1],st[2])
def hadd(r,dig):
    h=hcanon(r,dig)
    if h in hnodes: return hnodes[h]
    for i,g in enumerate(horder):
        if i in HSPLIT: continue
        if subsumes(('C',g[0],g[1],(),None),('C',h[0],h[1],(),None)) is not None: return i
    hnodes[h]=len(horder); horder.append(h); htodo.append(h); return hnodes[h]
NESTREQ=set(); HSPLIT=set()
def hsplit(h):
    # split first var in last run (count, then value) t->0 | t+1
    rr=dnorm(h[1][1]); v,c=rr[-1]
    x=c if not isconst(c) and c[0]<1 else v
    t=x[1][0][0]
    i=hnodes.get(h)
    if i is not None: HSPLIT.add(i)
    st=('C',h[0],h[1],(),None)
    for sub in (A(0,()),A(1,((t,1),))):
        s2=ssubst(st,{t:sub}); h2=hcanon(s2[1],s2[2])
        if h2 not in hnodes:
            hnodes[h2]=len(horder); horder.append(h2); htodo.append(h2)
    return True
hfails=[]
def head_apply(h,e):
    r,dig=h; runs=dig[1]; pf=dig[2]; m=dig[3]
    if e[0]=='app':
        pf2='He' if (pf=='He' or e[1]) else 'H'
        return [(r,('E',runs,pf2,m+max(0,e[2]-1)))]
    if e[0]=='dsp':
        li,lo,ext,aw=e[1],e[2],e[3],e[4]
        if aw: pass  # appended 1 before: rest nonempty, last digit 1 (in rest)
        mm=max(m-(1 if (lo<li and not ext) else 0),0)
        if pf=='He' or aw:
            return [(r,('E',runs,'He' if 0 in ext else 'H',mm))]
        outs=[(r,('E',runs,'He' if 0 in ext else 'H',mm))]
        rr=dnorm(runs)
        if not rr and mm<1: hfails.append((h,e,'empty'));
        if rr:
            v,c=rr[-1]
            if c[0]<1:
                outs.append(None)  # needs split; handled by caller
                return outs
            if v[0]>=li:
                d2=('E',rr[:-1]+((v,Asub_c(c,1)),(Aadd(Asub_c(v,li),Aconst(lo)),Aconst(1))),'He' if ext[1:2]==(0,) else 'H',mm)
                outs.append((r,d2))
            elif not isconst(v): outs.append(None)
        return outs
    if e[0]=='C':
        if pf=='He': return [(r,('E',runs,'H',m))]
        st=('C',r,dig,(L_('001'),),'S')
        res=cstep_H(st)
        if res[0]!='ok': return [('REQ',res)]
        out=[]
        for o in res[1]:
            if o[0]=='Yg': NESTREQ.add(h); continue
            out.append((o[1],o[2]))
        return out
def head_explore():
    while htodo:
        if len(horder)%200==0 and len(horder)>0: print('  heads',len(horder),show(('C',horder[-1][0],horder[-1][1],(),None)),flush=True)
        if len(horder)>3000: print('HEAD CAP'); break
        h=htodo.popleft()
        if hnodes.get(h) in HSPLIT: continue
        for e in list(EFFECTS):
            outs=head_apply(h,e)
            for o in outs:
                if o is None:
                    if hnodes.get(h) not in HSPLIT: hsplit(h)
                    continue
                if o[0]=='REQ':
                    res=o[1]
                    if res[0] in ('split','splitm'):
                        for x in expand(('C',h[0],h[1],(),None),res): hadd(x[1],x[2])
                    else: hfails.append((h,e,res))
                    continue
                hadd(o[0],o[1])

# ---------------- windows ----------------
WIN_DONE=set(); wstats=collections.Counter(); wfails=[]
def has_even(dig):
    return dig[2]=='He' or any(parity(v)==0 for v,c in dnorm(dig[1]) if c[0]>=1)
def window_explore(h,tkey):
    """nest from head h (all odd, r=0 mod 6) at C tape node tkey"""
    st=('C',h[0],h[1],tkey[1],tkey[2])
    res=cstep_H(st)
    if res[0]!='ok': wfails.append(('nestreq',h,tkey,res)); return
    starts=[o for o in res[1] if o[0]=='Yg']
    nodes,order,edges,fails,nests,left=se.explore2(starts,maxn=MAXN)
    wstats['states']+=len(order); wstats['left']+=left
    for f in fails: wfails.append(('win',h,tkey,f))
    for s in order:
        if s[2][0]=='E' and s[2][2] in ('H','He'):
            hadd(s[1],s[2]); f=foldS((s[0],None,('O',99),s[3],s[4])); tadd((f[0],f[3],f[4]),has_even(s[2]))
# head-mode states are terminal in window exploration
_old_step=se.step
def step_win(st):
    if st[2][0]=='E' and st[2][2] in ('H','He'): return ('term',), None
    return _old_step(st)

def main():
    # initial: first nest window from sNest1
    start=('Yg',(3,()),('E',(((0,()),(5,())),),None,0),(L_('0100010100010100010100010100010100010'),),None)
    se.step=step_win
    nodes,order,edges,fails,nests,left=se.explore2([start],maxn=MAXN)
    se.step=_old_step
    print('init window',len(order),'fails',len(fails),'left',left)
    for s in order:
        if s[2][0]=='E' and s[2][2] in ('H','He'): hadd(s[1],s[2]); tadd((s[0],s[3],s[4]),has_even(s[2]))
    rnd=0
    while True:
        rnd+=1
        tape_explore(); print('tapes',len(torder),'effects',len(EFFECTS),flush=True); head_explore(); print('heads',len(horder),flush=True)
        cn=[k for k in torder if k[0]=='C' and not k[3]]
        todo=[(h,t) for h in list(NESTREQ) for t in cn if (h,t) not in WIN_DONE]
        print("tape done",len(torder),flush=True) if False else None
        print("round",rnd,'tapes',len(torder),'tfails',len(tfails),'heads',len(horder),'hfails',len(hfails),'effects',len(EFFECTS),'nestheads',len(NESTREQ),'new windows',len(todo),flush=True)
        if not todo: break
        if DUMPW:
            n0=len(torder)
        se.step=step_win
        for h,t in todo:
            WIN_DONE.add((h,t)); window_explore(h,t)
        se.step=_old_step
        if DUMPW:
            import collections as C3; cc=C3.Counter(k[0] for k in torder[n0:]); print('NEWTAPES',len(torder)-n0,cc)
            for k in torder[n0:n0+40]: print('NT',show((k[0],None,('O',99),k[1],k[2])))
            for h in list(NESTREQ)[:5]: print('NH',show(('C',h[0],h[1],(),None)))
        print('  windows',dict(wstats),'wfails',len(wfails),flush=True)
        if rnd>=MAXR: break
    import random
    for k in random.sample(torder,min(15,len(torder))): print('T',show((k[0],None,('O',99),k[1],k[2])))
    import collections as C2
    print('NTAGS',len(se.NEST_TAGS)); tc=C2.Counter(b[1] for b in se.NEST_TAGS)
    print('base tails',tc.most_common(8))
    for b,K in list(se.NEST_TAGS.items())[:40]: print('B',K,show(('C',None,('O',99),b[0],b[1])))
    for f in tfails[:5]: print('TFAIL',f)
    for f in hfails[:5]: print('HFAIL',f)
    for f in wfails[:5]: print('WFAIL',f[0],f[-1] if f[0]!='win' else (show(f[-1][0]),f[-1][1]))
main()
