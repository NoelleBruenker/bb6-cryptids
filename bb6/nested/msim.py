import re
from counter import counter
def alt(pre, head):
    m=re.fullmatch(head+r'((?:10)*)',pre); return None if m is None else len(m.group(1))//2
def stepD(E,c,ks):
    E=list(E)
    for k in ks: E=E+[c+1]+[0]*(2*k); c=0
    return E+[c+1]
def ypre(m,rest):
    # Y prefix after consuming word m
    if m==1 and not rest: return ''
    return '0'+'10'*(m-1)
def allodd(D): return all(d%2==1 for d in D)
def cstep(r,D):
    """counter step incl. r=3 left-end carry; None if left end needs nest/carry9"""
    c=counter(r,D)
    if len(c)==2: return c
    ks=[(d-1)//2 for d in D]
    if r==3:
        if not ks: return (3,[0,0])
        return (3, stepD([0]*(2*ks[0]+2),0,ks[1:]))
    return None
def bigend(ph,r,D,pre,F):
    """left end with all-odd D at r>3: nest (r=6j+6) or carry9 (r=6j+9)"""
    ks=[(d-1)//2 for d in D]
    if ph=='Dp' and pre=='' and not F: park=[1]; rest=[]
    elif ph=='X':
        jj=alt(pre,'10')
        if jj is None: return None
        park=[jj+1]; rest=list(F)
    elif ph=='Dp' and alt(pre,'0') is not None and alt(pre,'0')>=1:
        park=[alt(pre,'0')+1]; rest=list(F)
    else: return None
    if r%6==0:
        j=(r-6)//6; W=[3*k+2 for k in ks]+park+rest
        return ('N',('Y',3,tuple([0]*(2*j+1)),ypre(W[0],W[1:]),tuple(W[1:])))
    if r%6==3:
        j=(r-9)//6
        return ('C9',('Dp',3,(),'',tuple([3*j+2]+[3*k+2 for k in ks]+park+rest)))
    return None
def walk(r2,out,words,bump=False):
    """Dp-style walk over fuel words; out already includes lead.
    bump: the first digit produced by the walk is one higher (Y with prefix 0)."""
    out=list(out); words=list(words)
    if bump:
        n0=len(out); x=walk(r2,out,words)
        if x is None or len(x[2])<=n0: return None
        D=list(x[2]); D[n0]+=1; return (x[0],x[1],tuple(D),x[3],x[4])
    while words:
        w=words.pop(0)
        if w%3==2:
            out+= [0]*(2*((w-2)//3))+[1]; continue
        if w%3==0:
            out+= [0]*(2*((w-3)//3))+[0]
            if not words: return ('Dp',r2,tuple(out),'',())
            n=words.pop(0); return ('Dp',r2,tuple(out),'0'+'10'*n,tuple(words))
        t=(w-1)//3; out+=[0]*(2*t)
        if not words:
            return ('Dp',r2,tuple(out),'',())
        m=words.pop(0); return ('Y',r2,tuple(out),ypre(m,words),tuple(words))
    return ('Q',r2,tuple(out[:-1]),'',())
def rule(s):
    ph,r,D,pre,F=s; D=list(D)
    if not F and pre.endswith('1'): pre=pre+'0'   # trailing 0 of the last word merges into blank
    if ph=='Q':
        if D and pre=='' and not F: return ('Q1',('Dp',r,tuple(D[:-1]+[D[-1]+1,0]),'',F))
        return None
    c=cstep(r,D)
    if c is None: return bigend(ph,r,D,pre,F)
    r2,D2=c
    if ph=='Dp':
        if pre=='' and not F: return ('D0',('Dp',r2,tuple(D2),'',F))
        if pre=='': x=walk(r2,D2+[0],F); return None if x is None else ('DW',x)
        n=alt(pre,'0')
        if n is not None and n>=1:
            x=walk(r2,D2,[n+1]+list(F)); return None if x is None else ('DH',x)
        return None
    if ph=='Y':
        if pre=='' and not F: return ('YE',('Q',r2,tuple(D2),'',()))
        if pre=='0' and tuple(F)==(1,):
            return ('Y0end',('X',r2,tuple(D2),'10'*4,()))
        if pre=='0' and F:
            x=walk(r2,D2,[F[0]+1]+list(F[1:]),bump=True); return None if x is None else ('Y0',x)
        j=alt(pre,'010')
        if j is not None: return ('Y',('X',r2,tuple(D2),'10'+'10'*j,F))
        return None
    if ph=='X':
        j=alt(pre,'10')
        if j is not None:
            x=walk(r2,D2,[j+1]+list(F)); return None if x is None else ('X',x)
    return None
