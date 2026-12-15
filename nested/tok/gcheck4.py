# abstract closure check of the tape grammar G under the complete macro rule set
import collections
def cl(s): return s%3 if isinstance(s,int) else int(s[1])
def inc(s): return {1:[2],2:['c0'],'c0':['c1'],'c1':['c2'],'c2':['c0']}[s]
def dec(s): return {1:[0],2:[1],'c0':[2,'c2'],'c1':['c0'],'c2':['c1']}[s]
E=('E',)
# tails: 'A' = I (top), 'B' = inside a segment
def tail_expand(q):
    out=[]
    if q=='A': out.append((E,None))
    for s in (2,'c2'): out.append((('W',s),'B'))
    for s in (1,'c1'): out.append((('W',s),'A'))
    return out
def expand(toks,q,n):
    for i,t in enumerate(toks[:n]):
        if t==('R',):
            pre=toks[:i]; post=toks[i+1:]
            yield from expand(pre+post,q,n)
            for s in (2,'c2'): yield from expand(pre+(('W',s),('R',))+post,q,n)
            return
    if len(toks)>=n or q is None: yield toks,q; return
    for t,q2 in tail_expand(q):
        yield from expand(toks+(t,),q2,n)
# grammar DFA over class symbols
def sym(t):
    if t==('R',): return 'R'
    if t==E: return 'E'
    if t[0]=='X': return 'X'
    if t[0]=='H': return 'H'
    return 'FTZ'[[1,2,0].index(cl(t[1]))]
G={('s0','X'):'A',('s0','F'):'A',('s0','T'):'sT',('s0','Z'):'sZ',
   ('A','E'):'acc',('A','T'):'B',('A','F'):'A',('B','T'):'B',('B','F'):'A',
   ('sT','E'):'acc',('sT','H'):'A',('sZ','F'):'sZ1',('sZ','T'):'B',('sZ1','E'):'acc'}
def incl(state,q):
    # is L_tail(q) subset of L_G(state)?
    seen=set(); todo=[(state,q)]
    while todo:
        s,qq=todo.pop()
        if (s,qq) in seen: continue
        seen.add((s,qq))
        for t,q2 in tail_expand(qq):
            ns=G.get((s,sym(t)))
            if ns is None: return False
            if q2 is None:
                if ns!='acc': return False
            else: todo.append((ns,q2))
    return True
def ingrammar(toks,q):
    if ('R',) in toks:
        i=toks.index(('R',))
        return ingrammar(toks[:i]+toks[i+1:],q) and all(ingrammar(toks[:i]+(('W',w),('W',w),)+toks[i+1:],q) for w in (2,))
    s='s0'
    for t in toks:
        s=G.get((s,sym(t)))
        if s is None: return False
        if s=='acc': return q is None and t==toks[-1]
    if q is None: return s=='acc'
    return incl(s,q)
def mk(kind,d,toks,q):
    if len(toks)>6 and q is not None: pass
    return (kind,d,tuple(toks),q)
N=9
ODD1=[1,3,5,7,9,'B1']; ODD3=[3,5,7,9,'B1']
def dcore(d):
    if d=='B0': return ['B1',9]
    if d=='B1': return ['B0']
    return [d-1]
bad=collections.Counter(); badex={}
BIG=[0]
NESTBAD=collections.Counter(); NESTEX={}
def walker(kind,d,toks,q):
    out=[]
    for tk,qq in expand(toks,q,3):
        t0=tk[0]; rest=tk[1:]
        if t0==E:
            if kind=='Aw': out.append(mk('C','O1',[('W',1),E],None))
            else: bad[('PCblank',)]+=1
            continue
        if t0[0]=='X':
            if kind=='PC':
                for s in ([1] if t0[1]==0 else inc(t0[1])): out.append(mk('C',d,(('W',s),)+rest,qq))
            else: bad[('AwX',)]+=1
            continue
        if t0[0]=='H':
            if kind!='Aw': bad[('PC-H',)]+=1; continue
            p=t0[1]; t1=rest[0]
            if cl(p)==2 and t1!=E and t1[0]=='W':
                for s in inc(t1[1]): out.append(mk('C', d if p==2 else 'O3', (('W',s),)+rest[1:],qq))
            elif p==1 and t1==E: out.append(mk('C',d,[('W','c1'),E],None))
            else: bad[('AwH',p,sym(t1))]+=1; badex.setdefault(('AwH',p,sym(t1)),(kind,d,tk,qq))
            continue
        n=t0[1]; c=cl(n); t1=rest[0]
        if c==2:
            out.append(mk('Aw', d if n==2 else 'O3', rest, qq)); continue
        if c==0:
            if t1==E: out.append(mk('C','O1' if n=='c0' and False else 'O1',[('W',1),E],None))
            elif t1[0]=='W':
                for s in inc(t1[1]): out.append(mk('C','O1',(('W',s),)+rest[1:],qq))
            else: bad[('Z-H',)]+=1
            continue
        nd = d if n==1 else 'O3'
        if t1==E: out.append(mk('C',nd,[('W',1),E],None)); continue
        if t1[0]=='H': bad[('F-H',n)]+=1; badex.setdefault(('F-H',n),(kind,d,tk,qq)); continue
        m=t1[1]
        if m!=1:
            for j1 in dec(m):
                for j in ([0] if j1==1 else [] if j1==0 else dec(j1) if not isinstance(j1,int) else [j1-1]):
                    out.append(mk('C',nd,(('X',j),)+rest[1:],qq))
            continue
        for tk2,q2 in expand(tk,qq,3):
            t2=tk2[2]
            if t2==E: out.append(mk('C',nd,[('W',2),E],None))
            elif t2[0]=='W': out.append(mk('C',nd,(('W',2),('H',t2[1]))+tk2[3:],q2))
            else: bad[('Y00H',)]+=1
    return out
def norm(st):
    kind,d,toks,q=st
    # truncate explicit tokens back into tail when possible: keep at most 4 explicit
    while len(toks)>4 and q is not None:
        # fold last token into tail state if consistent: last token class c1 -> tail A, c2 -> tail B (approx: only valid if the tail after it is same lang)
        t=toks[-1]
        if sym(t)=='F' and q=='A': toks=toks[:-1]; q='A'
        elif sym(t)=='T' and q in('A','B'): toks=toks[:-1]; q='B'
        elif len(toks)>=2 and toks[-2]==('R',) and sym(t)=='F' and q=='A': toks=toks[:-2]; q='B'
        else: break
    if len(toks)>7: BIG[0]+=1; return None
    return (kind,d,toks,q)
def succ(st):
    kind,d,toks,q=st
    if kind=='C':
        r=[]
        if d!=0:
            for v in dcore(d): r.append(('PC',v,toks,q))
        else:
            for v in ODD1: r.append(('PC',v,toks,q))
            if d!=0: pass
            elif sym(toks[0])=='F' and ingrammar(toks,q) and (len(toks)==1 or toks[1]==E or True):
                # old T = F . I  ->  c2* F I  is in I(A)
                okI = all(True for _ in [0])
                for j in (0,'c0'):
                    r.extend([('C',v,(('X',j),('R',))+toks,q) for v in (1,3,7,'B1')])
            else:
                NESTBAD[(sym(toks[0]),)] += 1; NESTEX.setdefault(sym(toks[0]),st)
        return r
    res=[]
    for (k,dd,tt,qq) in walker(kind,d,toks,q):
        for v in (ODD1 if dd=='O1' else ODD3 if dd=='O3' else [dd]): res.append((k,v,tt,qq))
    return res
starts=[('C',d,(('W',1),E),None) for d in list(range(10))+['B0','B1']]
seen=set(); todo=list(starts); par={s:None for s in starts}; viol=[]
while todo:
    st=todo.pop()
    for n in succ(st):
        n=norm(n)
        if n is None: continue
        if n not in par:
            par[n]=st; todo.append(n)
            if n[0]=='C' and not ingrammar(n[2],n[3]): viol.append(n)
print('states',len(par),'violations',len(viol)); print('bad',bad); print('nest at non-F front',NESTBAD)
for v in viol[:3]:
    p=v; path=[]
    while p: path.append(p); p=par[p]
    for s in reversed(path[:12]): print('  ',s)
    print()
for k,v in badex.items(): print(k,v)
print('BIG',BIG)
for k,v in NESTEX.items():
    p=v; path=[]
    while p: path.append(p); p=par[p]
    print('NEST',k); [print('   ',x) for x in reversed(path[:10])]
