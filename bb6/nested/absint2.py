"""Abstract interpretation of msim.rule (session 2 semantics).
D abstraction: (phi, last) with phi=1 iff rightmost digit !=1 is 0; last in E z o g (empty, 0, 1, >=2).
r: '3' or '>'.  Word classes: '1','A'(3t+1,t>=1),'B0'(2),'Bk'(3k+2,k>=1),'C'(3t+3).
Fuel: tuple; 'B+' = one or more B words; with widening to 'ANY' beyond K tokens."""
import sys
from collections import deque
K=int(sys.argv[1]) if len(sys.argv)>1 else 6
BAD={}
def shift(c): return {'1':'B0','A':'Bk','B0':'C','Bk':'C','C':'A'}[c]
def unshift(c): return {'A':['C'],'B0':['1'],'Bk':['A'],'C':['B0','Bk'],'1':[]}[c]
def popw(F):
    if not F: yield (None,()); return
    t=F[0]; rest=F[1:]
    if t=='B+':
        for c in ('B0','Bk'): yield (c,rest); yield (c,('B+',)+rest)
    elif t=='ANY':
        for c in ('1','A','B0','Bk','C'): yield (c,('ANY',))
        yield (None,())
    else: yield (t,rest)
def norm(F):
    o=[]
    for t in F:
        if t in('B0','Bk','B+') and o and o[-1] in('B0','Bk','B+'): o[-1]='B+'
        else: o.append(t)
        if t=='ANY': break
    if len(o)>K: o=o[:K]+['ANY']
    return tuple(o)
def ap(D,d):
    phi,last,sz=D
    if d=='z': phi=1
    elif d in('ge','go'): phi=0
    return (phi,d,min(2,sz+1))
def bumpd(d): return {'z':'o','o':'ge','ge':'go','go':'ge'}[d]
def alloddposs(D):
    phi,last,sz=D
    return sz==0 or (phi==0 and last in('o','go'))
def counter(D,r):
    phi,last,sz=D; out=[]
    if sz==0 and r=='3': return [('c',(1,'z',2),'3')]
    if alloddposs(D) and r=='>': out.append(('big',None,None))
    if sz==0: return out
    rs=('3','>') if r=='3' else ('>',)
    # not all odd (or r=3): ordinary step. Output ends with c+1>=1, or rawD([])=[] when D=[0]
    for r2 in rs:
        for l2 in ('o','ge','go'):
            for s2 in (1,2):
                out.append(('c',(1-phi,l2,s2),r2))
        if sz==1 and last=='z': out.append(('c',(0,'E',0),r2))
    return out
def wd(c):
    return {'B0':['o'],'Bk':['z','o'],'A':['z'],'1':[],'C':['z']}[c]
def walk(D,r,F,bump,src):
    """F: fuel tuple whose first entry is the first word class. yields successor states"""
    # state: D, Dq (D before last 'o' of a B word, or None), F, bump pending(bool), napp(0,1,2)
    st=[(D,None,F,bump,0)]; vis=set()
    while st:
        x=st.pop()
        if x in vis: continue
        vis.add(x); D,Dq,F,bp,na=x
        for c,rest in popw(F):
            if c is None:
                if Dq is None: BAD[('walk exhausted w/o B',src)]=1; continue
                if bp: BAD[('bump unused at Q',src)]=1; continue
                if na<=1 and bump: BAD[('bump digit dropped',src)]=1; continue
                yield ('Q',None,Dq,r,()); continue
            digs=wd(c); D2=D; nbp=bp; Dq2=None; na2=na
            for i,d in enumerate(digs):
                if nbp: d=bumpd(d); nbp=False
                if c in('B0','Bk') and i==len(digs)-1: Dq2=D2
                D2=ap(D2,d); na2=min(2,na2+1)
            if c in('B0','Bk'):
                st.append((D2,Dq2,norm(rest),nbp,na2)); continue
            if nbp and c=='C': BAD[('bump pending at C?',src)]=1
            pops=list(popw(rest))
            for m,rest2 in pops:
                if nbp: BAD[('bump pending at stop',c,src)]=1; continue
                if m is None: yield ('Dp0',None,D2,r,()); continue
                if c=='C': yield ('DpH',shift(m),D2,r,norm(rest2)); continue
                if m=='1':
                    if not rest2: yield ('YE',None,D2,r,())
                    else: yield ('Y0',None,D2,r,norm(rest2))
                else: yield ('Yj',m,D2,r,norm(rest2))
def bigend(ph,w,D,F):
    phi,last,sz=D
    if ph=='Dp0': park=('1',); rest=()
    elif ph in('X','DpH'): park=(w,); rest=F
    else: BAD[('bigend in',ph)]=1; return
    ks=() if sz==0 else ('B+',)
    W=norm(ks+park+rest)
    for m,rest2 in popw(W):
        if m is None: BAD[('nest empty',)]=1; continue
        if m=='1':
            yield ('YE',None,(1,'z',2),'3',()) if not rest2 else ('Y0',None,(1,'z',2),'3',norm(rest2))
        else: yield ('Yj',m,(1,'z',2),'3',norm(rest2))
    yield ('DpF',None,(0,'E',0),'3',norm(('B+',)+W))
def succ(s):
    ph,w,D,r,F=s
    if ph=='Q':
        if D[2]==0: BAD[('Q empty',)]=1; return
        yield ('Dp0',None,(1,'z',2),r,()); return
    for kind,D2,r2 in counter(D,r):
        if kind=='big': yield from bigend(ph,w,D,F); continue
        if ph=='Dp0': yield ('Dp0',None,D2,r2,())
        elif ph=='DpF': yield from walk(ap(D2,'z'),r2,F,False,'DpF')
        elif ph=='DpH': yield from walk(D2,r2,(w,)+F,False,'DpH')
        elif ph=='YE': yield ('Q',None,D2,r2,())
        elif ph=='Y0':
            if F==('1',): yield ('X','A',D2,r2,())
            else:
                for m,rest in popw(F):
                    if m is None: BAD[('Y0 empty',)]=1; continue
                    if m=='1' and not rest: yield ('X','A',D2,r2,()); continue
                    yield from walk(D2,r2,(shift(m),)+rest,True,'Y0')
        elif ph=='Yj':
            for c in unshift(w): yield ('X',c,D2,r2,F)
            if w=='1': BAD[('Yj with m=1',)]=1
        elif ph=='X': yield from walk(D2,r2,norm((w,)+F),False,'X')
def main():
    start=('Dp0',None,(0,'o',2),'>',())
    par={start:None}; q=deque([start]); firstbad={}
    while q:
        s=q.popleft()
        before=set(BAD)
        for t in succ(s):
            if t not in par: par[t]=s; q.append(t)
        for b in set(BAD)-before: firstbad[b]=s
    print('states',len(par))
    for b,s in firstbad.items():
        print('BAD',b)
        path=[]; x=s
        while x is not None and len(path)<12: path.append(x); x=par[x]
        for p in reversed(path): print('    ',p)
    if len(sys.argv)>2:
        for s in sorted(par,key=str): print(s)
main()
