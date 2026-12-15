# Coarse closure: digits arbitrary ('O'), r arbitrary, tape = any sequence of W_n, X_j, H_p tokens.
import sys, collections
import se
from se import *
W=lambda c: (L_('00'),R_(0,W6,0),L_('10'*c)) if c else (L_('00'),R_(0,W6,1))
XT=lambda c: (L_('0010110'),R_(0,W6,0),L_('10'*c)) if c else (L_('0010110'),R_(0,W6,0))
HT=lambda c: (L_('0'),R_(0,W6,0),L_('10'*c)) if c else (L_('0'),R_(0,W6,1))
TOK=sys.argv[2] if len(sys.argv)>2 else 'WXH'
WP=lambda nx:[(W(1),nx),(W(2),nx),(W(0),nx)]
ENDW=[((L_('0010'),),None)]
if TOK=='T1':
    W01=lambda nx:[(W(1),nx),(W(0),nx)]
    se.setG({'S':WP('S')+ENDW,
             'T1':W01('T1n')+[(W(2),'T1')]+[(XT(c),'S') for c in range(3)]+ENDW,
             'T1n':W01('T1n')+[(W(2),'T1')]+ENDW})
else:
    prods=WP('S')
    if 'X' in TOK: prods+=[(XT(c),'S') for c in range(3)]
    if 'H' in TOK: prods+=[(HT(c),'S') for c in range(3)]
    se.setG({'S':prods+ENDW+[(XT(c),None) for c in range(3)]})
se.WINDOWS=True; se.HMODE=False; se.COARSE=False; se.WEAKK=False
KS=set()
def parse_into(segs,tag,tl):
    segs=norm(segs,tl is None)
    if not segs: return tl==tag or (tag in ('T1','T1n') and tl=='S') or (tag=='T1' and tl=='T1n')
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
    if tl in ('S',None) and parse_into(segs,'S',tl): return 'S'
    if TOK=='T1' and tl in ('S','T1','T1n',None) and parse_into(segs,'T1',tl): return 'T1n'
    base=(segs,tl)
    if base in se.NEST_TAGS: return se.NEST_TAGS[base]
    K='KX%d'%len(se.NEST_TAGS); K2=K+"'"
    K3=K+'w'
    G[K]=[(se.VRUN,K2),(se.WBIG,K3)]; G[K2]=[(se.WBIG,K3),base]; G[K3]=[(se.VRUN,K2),(se.WBIG,K3),base]
    se.NEST_TAGS[base]=K
    return K
se.nest_tags=nest_tags
ODIG=('O',99)
def window_start(N):
    K=nest_tags(N)
    return ('Yg',(3,()),('E',(((0,()),A(1,((0,2),))),),None,0),(L_('0'),R_(1,W6,0),L_('10')),K)
se.window_start=window_start
def ktail_ok(tl):
    if tl in (None,'S','T1','T1n'): return True
    b=[b for b,K in se.NEST_TAGS.items() if K==tl.rstrip("'w")]
    if not b: return False
    segs,btl=b[0]
    if btl not in (None,'S','T1','T1n'): return False
    return parse_into(segs,'T1',btl)
def dlen(dig):
    return sum(c[0] for v,c in dnorm(dig[1]))
MINL=int(sys.argv[3]) if len(sys.argv)>3 else 4
def can_exit(st):
    k,r,dig,segs,tail=st
    if dig[0]!='E' or dig[2] is not None: return False
    if dlen(dig)<MINL: return False
    if not se.s1_legal(segs): return False
    return ktail_ok(tail)
def exit_state(st):
    k,r,dig,segs,tail=st
    if tail in (None,'S','T1','T1n'): t2=tail
    elif tail.endswith("'") or tail.endswith('w'): t2='T1'
    else: t2='T1n'
    return canon((k,None,ODIG,segs,t2))
se.can_exit=can_exit; se.exit_state=exit_state
_step=se.step
def step2(st):
    res,extra=_step(st)
    if extra and res[0]=='ok':
        # case B: empty digits, tape starts 001
        k,r,dig,segs,tail=st
        mm=smatch([('b',0),('b',0),('b',1)],norm(segs,tail is None),tail)
        pass
    return res,extra
se.step=step2
MAXN=int(sys.argv[1]) if len(sys.argv)>1 else 20000
starts=[('C',None,ODIG,(L_('0010'),),None), ('C',None,ODIG,(),'S')]+([('C',None,ODIG,(),'T1n')] if TOK=='T1' else [])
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
par={}
for i,e in edges.items():
    if len(e)>2:
        for j in e[2]: par.setdefault(j,(i,e[0],e[1]))
def path(j,n=10):
    out=[]
    while j is not None and n>0:
        out.append(show(order[j])+'   <-'+str(par.get(j,(None,'root'))[1:])); j=par.get(j,(None,))[0]; n-=1
    return out
import re
jk=[i for i,s in enumerate(order) if any(show(s)==show(f[0]) for f in fails[:1])]
if jk:
    print('PATH'); [print('  ',x) for x in path(jk[0],40)]
for b,K in list(se.NEST_TAGS.items())[:25]: print('B',K,show(('C',None,ODIG,b[0],b[1])))
