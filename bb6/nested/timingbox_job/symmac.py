"""Symbolic macro simulator: msim2 rules on run-length D and F, with batching."""
from sym import step as sstep, norm, run_budget, unpack
def T(m): return isinstance(m,int)
def dlen(R): return sum(c for d,c in R)
def fpop(F):
    """pop first token from RLE fuel (list of [tok,c]); returns tok, newF"""
    t,c=F[0]
    return t, ([[t,c-1]]+F[1:] if c>1 else F[1:])
def fpush(t,F): return normF([[t,1]]+F)
def normF(F):
    out=[]
    for t,c in F:
        if c==0: continue
        if out and out[-1][0]==t: out[-1][1]+=c
        else: out.append([t,c])
    return out
def cstep(r,R):
    x=sstep(r,R,accel=False)
    if x is None: return None
    return x[0],x[1]
def ypre_e(m,restF):
    if T(m):
        if m==1: return ('E',) if not restF else ('0',)
        return ('j',m-2)
    return ('k',m[1])
def digits_to_words(R):
    return normF([[3*((d-1)//2)+2,c] for d,c in R])
def bigend(ph,r,R,e,F):
    if ph=='Dp' and e==('D',) and not F: park=[[1,1]]; rest=[]
    elif ph=='X': park=[[e[1]+1,1]]; rest=F
    elif ph=='Dp' and e[0]=='H': park=[[e[1]+1,1]]; rest=F
    elif ph=='Y' and e[0]=='j': park=[[('J',e[1]),1]]; rest=F
    elif ph=='Y' and e[0]=='0': park=[[('J',-1),1]]; rest=F
    elif ph=='Y' and e[0]=='E': park=[[2,1]]; rest=[]
    else: return None
    if r%6==0:
        j=(r-6)//6; W=normF(digits_to_words(R)+park+rest)
        w0,W1=fpop(W)
        return ('N',('Y',3,[[0,2*j+1]],ypre_e(w0,W1),W1))
    if r%6==3:
        j=(r-9)//6
        return ('C9',('Dp',3,[],('D',),normF([[3*j+2,1]]+digits_to_words(R)+park+rest)))
    return None
def walk(r2,out,F,bump=False):
    out=[list(x) for x in out]; F=[list(x) for x in F]
    n0=dlen(out); bumped=not bump
    def app(runs):
        nonlocal out,bumped
        runs=[x for x in runs if x[1]>0]
        if not bumped and runs:
            d,c=runs[0]; runs=[[d+1,1]]+([[d,c-1]] if c>1 else [])+runs[1:]; bumped=True
        out=norm(out+runs)
    while F:
        w,c=F[0]
        if not T(w):
            F=fpop(F)[1]
            if w[1]>=0:
                if not bumped: return None
                return ('X',r2,out,('X',w[1]),F)
            return None
        if w%3==2:
            k=(w-2)//3
            if k==0: app([[1,c]])
            else:
                if c>10**5: raise OverflowError('walk huge')
                for _ in range(c): app([[0,2*k],[1,1]])
            F=F[1:]; continue
        F=fpop(F)[1]
        if w%3==0:
            app([[0,2*((w-3)//3)+1]])
            if not bumped: return None
            if not F: return ('Dp',r2,out,('D',),[])
            n,F=fpop(F)
            if not T(n): return None
            return ('Dp',r2,out,('H',n),F)
        t=(w-1)//3; app([[0,2*t]])
        if not bumped: return None
        if not F: return ('Dp',r2,out,('D',),[])
        m,F=fpop(F); return ('Y',r2,out,ypre_e(m,F),F)
    if not bumped: return None
    # Q(out[:-1])
    o=[list(x) for x in out]; o[-1][1]-=1
    return ('Q',r2,norm(o),('Q',),[])
def merge(r,R):
    R=[list(x) for x in R]; assert R and R[-1][0]==1
    R[-1][1]-=1; R=norm(R)
    if R: R[-1]=[R[-1][0],R[-1][1]]; d,c=R[-1]; R=R[:-1]+([[d,c-1]] if c>1 else [])+[[d+1,1]]; return r,norm(R)
    return r+3,[]
def rule(s):
    ph,r,R,e,F=s
    if ph=='Q':
        if R and not F:
            R=[list(x) for x in R]; d,c=R[-1]; R=R[:-1]+([[d,c-1]] if c>1 else [])+[[d+1,1],[0,1]]
            return ('Q1',('Dp',r,norm(R),('D',),[]))
        return None
    c=cstep(r,R)
    if c is None: return bigend(ph,r,R,e,F)
    r2,R2=c
    if ph=='Dp':
        if e==('D',) and not F: return ('D0',('Dp',r2,R2,('D',),[]))
        if e==('D',): x=walk(r2,norm(R2+[[0,1]]),F); return None if x is None else ('DW',x)
        x=walk(r2,R2,fpush(e[1]+1,F)); return None if x is None else ('DH',x)
    if ph=='Y':
        if e==('E',): return ('YE',('Q',r2,R2,('Q',),[]))
        if e==('0',):
            if F==[[1,1]]: return ('Y0end',('X',r2,R2,('X',3),[]))
            if not T(F[0][0]): return None
            t,F1=fpop(F)
            x=walk(r2,R2,fpush(t+1,F1),bump=True); return None if x is None else ('Y0',x)
        if e[0]=='j': return ('Y',('X',r2,R2,('X',e[1]),F))
        if e[0]=='k':
            c2=cstep(r2,R2)
            if c2 is None: return None
            r3,R3=merge(*c2)
            x=walk(r3,R3,fpush(e[1]+3,F)); return None if x is None else ('Yk',x)
    if ph=='X':
        x=walk(r2,R2,fpush(e[1]+1,F)); return None if x is None else ('X',x)
    return None
def batch(s):
    """accelerate common patterns. returns (tag,newstate,macro_steps) or None"""
    ph,r,R,e,F=s
    if ph=='Dp' and e==('D',) and not F:
        r2,R2,u,big,ops=run_budget(r,R,None,max_ops=3000000)
        if not big: raise RuntimeError('no bigend?')
        if u==0: return None
        return ('PURE',('Dp',r2,R2,('D',),[]),u)
    if ph=='X' and e==('X',0) and F and F[0][0]==2 and F[0][1]>=2:
        c=F[0][1]-1
        r2,R2,u,big,ops=run_budget(r,R,2*c)
        if u%2==1:
            return ('YLEFT',('Y',r2,R2,('j',0),normF([[2,c-u//2]]+F[1:])),u)
        F2=normF([[2,c-u//2+1]]+F[1:]) if True else None
        return ('XRUN',('X',r2,R2,('X',0),F2),u)
    if ph=='Dp' and e==('H',2) and F and F[0][0]==2 and F[0][1]>=2 and len(R)>=1:
        d,cl=R[-1]
        if d==0 and cl==1 and len(R)>=2 and R[-2][0]%2==1 and R[-2][1]==1:
            c=F[0][1]-1
            R2=[list(x) for x in R[:-2]]+[[R[-2][0]+2*c,1],[0,1]]
            return ('HRUN',('Dp',r,norm(R2),('H',2),normF([[2,1]]+F[1:])),c)
    return None
