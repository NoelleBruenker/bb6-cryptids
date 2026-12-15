# Coarse closure: digits arbitrary ('O'), r arbitrary, tape = any sequence of W_n, X_j, H_p tokens.
import sys, collections
import se
from se import *
W=lambda c: (L_('00'),R_(0,W6,0),L_('10'*c)) if c else (L_('00'),R_(0,W6,1))
XT=lambda c: (L_('0010110'),R_(0,W6,0),L_('10'*c)) if c else (L_('0010110'),R_(0,W6,0))
HT=lambda c: (L_('0'),R_(0,W6,0),L_('10'*c)) if c else (L_('0'),R_(0,W6,1))
TOK=sys.argv[2] if len(sys.argv)>2 else 'WXH'
prods=[(W(1),'S'),(W(2),'S'),(W(0),'S')]
if 'X' in TOK: prods+=[(XT(c),'S') for c in range(3)]
if 'H' in TOK: prods+=[(HT(c),'S') for c in range(3)]
END=[(W(1),None),(W(2),None),(W(0),None)]
se.setG({'S':prods+END})
se.WINDOWS=True; se.HMODE=False; se.COARSE=False; se.WEAKK=False
se.can_exit=lambda st: False
KS=set()
def parse_into(segs,tag,tl):
    segs=norm(segs,tl is None)
    if not segs: return tl==tag or (tl in KS)
    if tl is None:
        for ps,nx in G[tag]:
            if nx is None:
                m=se.match_prefix(norm(ps,True),segs)
                if m is not None and not norm(m,False): return True

    for ps,nx in G[tag]:
        if nx is None: continue
        m=se.match_prefix(norm(ps,False),segs)
        if m is not None and parse_into(m,nx,tl): return True
    return False
def nest_tags(N):
    segs,tl=N[3],N[4]
    if tl is not None and tl.rstrip("'") in KS: tl='S'
    if parse_into(segs,'S',tl): return 'S'
    base=(segs,tl)
    if base in se.NEST_TAGS: return se.NEST_TAGS[base]
    K='KX%d'%len(se.NEST_TAGS); K2=K+"'"
    G[K]=[(se.VRUN,K2),(se.WBIG,K),base]; G[K2]=[(se.WBIG,K),base]
    se.NEST_TAGS[base]=K
    return K
se.nest_tags=nest_tags
ODIG=('O',99)
def window_start(N):
    K=nest_tags(N)
    return ('Yg',None,ODIG,(L_('0'),R_(0,W6,0),L_('10')),K)
se.window_start=window_start
_step=se.step
def step2(st):
    res,extra=_step(st)
    if extra and res[0]=='ok':
        # case B: empty digits, tape starts 001
        k,r,dig,segs,tail=st
        mm=smatch([('b',0),('b',0),('b',1)],norm(segs,tail is None),tail)
        if mm[0]=='ok': res=(res[0],res[1]+[('Yg',None,ODIG,mm[2],tail)],res[2])
        elif mm[0]=='split': return mm,None
    return res,extra
se.step=step2
MAXN=int(sys.argv[1]) if len(sys.argv)>1 else 20000
starts=[('C',None,ODIG,(L_('0010'),),None), ('C',None,ODIG,(),'S')]
nodes,order,edges,fails,nests,left=se.explore2(starts,maxn=MAXN)
print('states',len(order),'fails',len(fails),'left',left,'tags',len(se.NEST_TAGS))
fc=collections.Counter(str(f[1])[:50] for f in fails)
for k,v in fc.most_common(12): print(v,k)
seen=set()
for s,r in fails:
    key=str(r)[:50]
    if key in seen: continue
    seen.add(key); print('FAIL',show(s),r)
    if len(seen)>12: break
for b,K in list(se.NEST_TAGS.items())[:25]: print('B',K,show(('C',None,ODIG,b[0],b[1])))
