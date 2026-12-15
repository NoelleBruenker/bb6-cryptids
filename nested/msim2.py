"""Macro rules v2: structured right ends and fuel tokens (int word m, or ('J',j) = parked X_j / Y junk).
State: (ph, r, D, e, F)  ph in Dp X Y Q ; e = right-end descriptor:
  Dp: ('D',) lead (pre '') or ('H',n) half word ; X: ('X',j) ; Y: ('E',) ('0',) ('j',j) ('k',j) ; Q: ('Q',)"""
import re
from msim import cstep, stepD
def T(m): return isinstance(m,int)
def tokstr(t):
    if T(t): return '00'+'10'*t
    return ('0010110'+'10'*t[1]) if t[1]>=0 else '00101'
def endstr(ph,e):
    if ph=='X': return '10'+'10'*e[1]
    if ph=='Q': return ''
    if ph=='Dp': return '' if e[0]=='D' else '0'+'10'*e[1]
    return {'E':lambda:'', '0':lambda:'0', 'j':lambda:'010'+'10'*e[1], 'k':lambda:'0110'+'10'*e[1]}[e[0]]()
def canon(s):
    ph,r,D,e,F=s
    return (ph,r,tuple(D),(endstr(ph,e)+''.join(tokstr(t) for t in F)).rstrip('0'))
def ypre_e(m,rest):
    """right end of Y after consuming token m"""
    if T(m):
        if m==1: return ('E',) if not rest else ('0',)
        return ('j',m-2)
    return ('k',m[1])
def bigend(ph,r,D,e,F):
    ks=[(d-1)//2 for d in D]
    if ph=='Dp' and e==('D',) and not F: park=[1]; rest=[]
    elif ph=='X': park=[e[1]+1]; rest=list(F)
    elif ph=='Dp' and e[0]=='H': park=[e[1]+1]; rest=list(F)
    elif ph=='Y' and e[0]=='j': park=[('J',e[1])]; rest=list(F)
    elif ph=='Y' and e[0]=='0': park=[('J',-1)]; rest=list(F)
    elif ph=='Y' and e[0]=='E': park=[2]; rest=[]
    else: return None
    if r%6==0:
        j=(r-6)//6; W=[3*k+2 for k in ks]+park+rest
        return ('N',('Y',3,tuple([0]*(2*j+1)),ypre_e(W[0],W[1:]),tuple(W[1:])))
    if r%6==3:
        j=(r-9)//6
        return ('C9',('Dp',3,(),('D',),tuple([3*j+2]+[3*k+2 for k in ks]+park+rest)))
    return None
def walk(r2,out,words,bump=False):
    out=list(out); words=list(words)
    if bump:
        n0=len(out); x=walk(r2,out,words)
        if x is None or len(x[2])<=n0: return None
        D=list(x[2]); D[n0]+=1; return (x[0],x[1],tuple(D),x[3],x[4])
    while words:
        w=words.pop(0)
        if not T(w):
            if w[1]>=0: return ('X',r2,tuple(out),('X',w[1]),tuple(words))
            return None
        if w%3==2:
            out+= [0]*(2*((w-2)//3))+[1]; continue
        if w%3==0:
            out+= [0]*(2*((w-3)//3))+[0]
            if not words: return ('Dp',r2,tuple(out),('D',),())
            n=words.pop(0)
            if not T(n): return None
            return ('Dp',r2,tuple(out),('H',n),tuple(words))
        t=(w-1)//3; out+=[0]*(2*t)
        if not words: return ('Dp',r2,tuple(out),('D',),())
        m=words.pop(0); return ('Y',r2,tuple(out),ypre_e(m,words),tuple(words))
    return ('Q',r2,tuple(out[:-1]),('Q',),())
def merge(r,D):
    D=list(D)
    assert D and D[-1]==1
    D.pop()
    if D: D[-1]+=1
    else: r+=3
    return r,D
def rule(s):
    ph,r,D,e,F=s; D=list(D)
    if ph=='Q':
        if D and not F: return ('Q1',('Dp',r,tuple(D[:-1]+[D[-1]+1,0]),('D',),()))
        return None
    c=cstep(r,D)
    if c is None: return bigend(ph,r,D,e,F)
    r2,D2=c
    if ph=='Dp':
        if e==('D',) and not F: return ('D0',('Dp',r2,tuple(D2),('D',),()))
        if e==('D',): x=walk(r2,D2+[0],F); return None if x is None else ('DW',x)
        x=walk(r2,D2,[e[1]+1]+list(F)); return None if x is None else ('DH',x)
    if ph=='Y':
        if e==('E',): return ('YE',('Q',r2,tuple(D2),('Q',),()))
        if e==('0',):
            if tuple(F)==(1,): return ('Y0end',('X',r2,tuple(D2),('X',3),()))
            if not T(F[0]): return None
            x=walk(r2,D2,[F[0]+1]+list(F[1:]),bump=True); return None if x is None else ('Y0',x)
        if e[0]=='j': return ('Y',('X',r2,tuple(D2),('X',e[1]),F))
        if e[0]=='k':
            c2=cstep(r2,D2)
            if c2 is None: return None
            r3,D3=merge(*c2)
            x=walk(r3,D3,[e[1]+3]+list(F)); return None if x is None else ('Yk',x)
    if ph=='X':
        x=walk(r2,D2,[e[1]+1]+list(F)); return None if x is None else ('X',x)
    return None
# ---- parsing TM macro states ----
TOK=[(re.compile(r'0010110((?:10)*)'),lambda g:('J',len(g)//2)),(re.compile(r'00((?:10)+)'),lambda g:len(g)//2),(re.compile(r'00101'),lambda g:('J',-1))]
def ptoks(s,i=0):
    if s[i:].strip('0')=='': return []
    for rx,f in TOK:
        for m in [rx.match(s,i)]:
            if not m: continue
            # try all shorter repetitions too
            g=m.group(1) if m.groups() else ''
            for L in range(len(g),-1,-2):
                if rx.pattern.startswith('00((') and L==0: continue
                end=i+(m.end()-i)-(len(g)-L)
                if end<len(s) and not s.startswith('00',end) and s[end:].strip('0')!='': continue
                r=ptoks(s,end)
                if r is not None: return [f(g[:L])]+r
    return None
def parse(ph,r,D,R):
    R=R+'0000'
    def tail(i):
        return ptoks(R,i)
    if ph=='Q': return ('Q',r,D,('Q',),())
    if ph=='X':
        m=re.match(r'10((?:10)*)',R); j=len(m.group(1))//2
        for jj in range(j,-1,-1):
            t=tail(2+2*jj)
            if t is not None: return ('X',r,D,('X',jj),tuple(t))
        return None
    if ph=='Dp':
        t=tail(0)
        if t is not None: return ('Dp',r,D,('D',),tuple(t))
        m=re.match(r'0((?:10)*)',R); n=len(m.group(1))//2
        for nn in range(n,0,-1):
            t=tail(1+2*nn)
            if t is not None: return ('Dp',r,D,('H',nn),tuple(t))
        return None
    if ph=='Y':
        if R.strip('0')=='': return ('Y',r,D,('E',),())
        m=re.match(r'0110((?:10)*)',R)
        if m:
            j=len(m.group(1))//2
            for jj in range(j,-1,-1):
                t=tail(4+2*jj)
                if t is not None: return ('Y',r,D,('k',jj),tuple(t))
        m=re.match(r'010((?:10)*)',R)
        if m:
            j=len(m.group(1))//2
            for jj in range(j,-1,-1):
                t=tail(3+2*jj)
                if t is not None: return ('Y',r,D,('j',jj),tuple(t))
        t=tail(1)
        if t is not None: return ('Y',r,D,('0',),tuple(t))
        return None
