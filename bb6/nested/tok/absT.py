# token-level abstraction of the passed region T; sizes in {0,1,2,'c0','c1','c2'} ('cK' = >=3, = K mod 3)
import itertools, collections
SZ=[0,1,2,'c0','c1','c2']
def cl(s): return s%3 if isinstance(s,int) else int(s[1])
def dec(s):  # s-1
    return {1:[0],2:[1],'c0':[2,'c2'],'c1':['c0'],'c2':['c1']}[s]
def inc(s): return {0:[1],1:[2],2:['c0'],'c0':['c1'],'c1':['c2'],'c2':['c0']}[s]
def add(a,b):
    if isinstance(a,int) and isinstance(b,int) and a+b<=2: return [a+b]
    return ['c%d'%((cl(a)+cl(b))%3)]
END=('E',)
K=5
B=set()     # interior bigrams (a,b), a,b tokens; tokens: ('W',s) ('H',s) ('X',s) END
def expand(T,n):
    """T=(toks, tail). yield (toks,tail) with >= n explicit tokens or ending in END"""
    toks,tail=T
    if len(toks)>=n or not tail: yield T; return
    last=toks[-1]
    for (a,b) in list(B):
        if a==last:
            if b==END: yield from expand((toks+(END,),False),n)
            else: yield from expand((toks+(b,),True),n)
def norm(toks,tail):
    if len(toks)>K and tail: toks=toks[:K]
    elif len(toks)>K and not tail:
        toks=toks[:K]; tail=True
    return (tuple(toks),tail)
debris=collections.Counter(); events=collections.Counter()
def walker(kind,T):
    out=[]
    for toks,tail in expand(T,3):
        t0=toks[0]
        if t0==END:
            if kind=='Aw': out.append(('C',(( ('W',1),END),False))); events['Q']+=1
            else: debris[('PCblank',)]+=1
            continue
        if t0[0]=='X':
            if kind=='Aw': debris[('AwX',)]+=1; continue
            for s in inc(t0[1]): out.append(('C',norm((('W',s),)+toks[1:],tail)))
            events['Xw']+=1; continue
        if t0[0]=='H': debris[(kind,'H')]+=1; continue
        n=t0[1]; t1=toks[1] if len(toks)>1 else None
        c=cl(n)
        if c==2:
            out.append(('Aw',norm(toks[1:],tail))); events['cross']+=1; continue
        if c==0:
            if n==0: debris[('W0',)]+=1; continue
            if t1==END: out.append(('C',((('W',1),END),False))); events['Dp_end']+=1; continue
            if t1[0]=='W':
                for s in inc(t1[1]): out.append(('C',norm((('W',s),)+toks[2:],tail)))
                events['Dp']+=1; continue
            debris[('c0then',t1[0])]+=1; continue
        # class 1
        if t1==END:
            if n==1: out.append(('C',((('W',1),END),False))); events['P']+=1
            else: debris[('c1END',)]+=1
            continue
        if t1[0]=='W':
            m=t1[1]
            if m==0: debris[('Ym0',)]+=1; continue
            if m!=1:
                for j in dec(m):
                    for jj in ([j-1] if isinstance(j,int) else (dec(j))):
                        pass
                # X_{m-2}
                for j1 in dec(m):
                    for j in (dec(j1) if j1!=0 else []):
                        out.append(('C',norm((('X',j),)+toks[2:],tail)))
                events['Y_X']+=1; continue
            # m==1: Yg T = '0' + t2..
            for toks2,tail2 in expand((toks,tail),3):
                t2=toks2[2]
                if t2==END: out.append(('C',((('W',2),END),False)))
                elif t2[0]=='W': out.append(('C',norm((('W',2),('H',t2[1]))+toks2[3:],tail2)))
                else: debris[('Y00',t2[0])]+=1
            events['Y_00']+=1; continue
        if t1[0]=='H':
            if n==1: debris[('halfrule',kind)]+=1
            else: debris[('c1H',)]+=1
            continue
        debris[('other',t1[0])]+=1
    return out
def nest(T):
    # X_{0|c0} (W{2|c2})^* T   ; enumerate up to 2 prepended words, plus 'many' via bigram closure
    res=[]
    toks,tail=T
    for j in (0,'c0'):
        for r in range(0,3):
            for ws in itertools.product([2,'c2'],repeat=r):
                res.append(('C',norm((('X',j),)+tuple(('W',w) for w in ws)+toks,tail)))
    return res
def bigrams(toks,tail):
    out=set()
    for a,b in zip(toks[1:],toks[2:]): out.add((a,b))
    return out
start=('C',((('W',1),END),False))
seen=set(); fronts=set()
def run():
    global seen
    changed=True
    while changed:
        changed=False
        todo=[start]+[s for s in seen]
        while todo:
            st=todo.pop()
            kind,T=st
            if st in seen and kind=='C' and st!=start and False: continue
            if kind=='C':
                for a,b in bigrams(*T):
                    if (a,b) not in B: B.add((a,b)); changed=True
                nxt=[('PC',T)]+nest(T)
            else:
                nxt=walker(kind,T)
            for n in nxt:
                if n not in seen: seen.add(n); todo.append(n); changed=True
        # loop again because B grew
        if changed:
            changed=False
            nb=len(B)
            # recompute with new B: re-walk all states
            before=len(seen)
            for st in list(seen):
                kind,T=st
                nxt=[('PC',T)]+nest(T) if kind=='C' else walker(kind,T)
                for a,b in (bigrams(*T) if kind=='C' else []): B.add((a,b))
                for n in nxt:
                    if n not in seen: seen.add(n)
            if len(seen)!=before or len(B)!=nb: changed=True
run()
print('states',len(seen),'bigrams',len(B))
print(sorted(B,key=str))
print('debris',debris)
print('events',events)
fr=collections.Counter((s[0],s[1][0][0]) for s in seen)
print(fr)
