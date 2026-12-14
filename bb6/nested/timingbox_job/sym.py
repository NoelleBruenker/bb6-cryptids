from tower import pow2, isH, H
def H_mul(ops,B1):
    # ops is a tower number sum c*2^E ; multiply by 2^B1
    return H.make([(e+B1,c) for e,c in ops.terms()])
"""Symbolic (run-length) counter with block laws. State: r, runs=[[d,c],...] (c may be huge)."""
def norm(R):
    out=[]
    for d,c in R:
        if c==0: continue
        if out and out[-1][0]==d: out[-1][1]+=c
        else: out.append([d,c])
    return out
def unpack(R):
    out=[]
    for d,c in R:
        if d==1: out.append([1,c])
        else:
            k=(d-1)//2
            if c>10**6: raise OverflowError('unpack huge')
            for _ in range(c): out+= [[0,2*k],[1,1]]
    return out
def flat(R): return [d for d,c in R for _ in range(c)]
def leftend(r,R):
    """all odd. r==3 carry or None (bigend)"""
    if r!=3: return None
    if not R: return (3,[[0,2]])
    D0=R[0][0]; k0=(D0-1)//2
    rest=[[D0,R[0][1]-1]]+R[1:]
    rest=norm(rest)
    # stepD(0^(2k0+2),0,ks): E=0^(2k0+2); for k in ks: E+=[c+1]+0^(2k); c=0 ; E+[c+1]
    out=[[0,2*k0+2]]; first=True
    for d,c in rest:
        k=(d-1)//2
        if c>10**6 and k>0: raise OverflowError
        if k==0:
            out.append([1,c]); first=False
        else:
            for _ in range(c): out+=[[1,1],[0,2*k]]
            first=False
    out.append([1,1])
    return (3,norm(out))
def step(r,R,accel=True,noE=False):
    """returns (r,R,steps) or None for bigend"""
    i=len(R)-1
    while i>=0 and R[i][0]%2==1: i-=1
    if i<0:
        x=leftend(r,R); return None if x is None else (x[0],x[1],1)
    b,cb=R[i]; tail=R[i+1:]
    onlyones=all(d==1 for d,c in tail); tb=sum(c for d,c in tail)
    if accel and b==0 and onlyones:
        L=cb; pre=R[:i]
        if L%2==1 and L>=3 and pre:
            e=(L-1)//2
            return (r,norm(pre+[[2*e+1,1],[1,pow2(e)-1+tb]]),pow2(e+1)-1)
        if L%2==0:
            if pre and pre[-1][0]==1 and len(pre)>=2:
                n=pre[-1][1]; y,cy=pre[-2]; e=L//2
                newpre=pre[:-2]+[[y,cy-1],[y+1,1]]
                return (r,norm(newpre+[[1,n-1],[2*e+1,1],[1,pow2(n+e)-1+tb]]),pow2(n+e+1)-1)
            if pre and pre[-1][0]!=1:
                y,cy=pre[-1]; e=L//2
                return (r,norm(pre[:-1]+[[y,cy-1],[y+L+1,1],[1,pow2(e)-1+tb]]),pow2(e+1)-1)
    # E-laws: P 0^L 1^B1 3 1^B2 with B1 large (tail re-forms after every prefix step)
    if accel and not noE and len(R)>=4 and i==len(R)-4 and b==0 and R[-2]==[3,1] and R[-1][0]==1 and R[-3][0]==1 and R[-3][1]>=64:
        B1=R[-3][1]; B2=R[-1][1]; L=cb; pre=R[:i]
        res=None
        if L%2==1:
            e=(L-1)//2
            if pre and pre[-1][0]==1 and len(pre)>=2:
                n=pre[-1][1]; y,cy=pre[-2]
                ops=pow2(n+e+2)-2
                res=pre[:-2]+[[y,cy-1],[y+1,1],[1,n-1],[L+2,1]]
            elif pre and pre[-1][0]!=1:
                y,cy=pre[-1]; ops=pow2(e+2)-2
                res=pre[:-1]+[[y,cy-1],[y+L+2,1]]
        else:
            e=L//2
            if pre:
                ops=pow2(e+1)-2
                res=pre+[[L+1,1]]
        if res is not None:
            dB2=ops*pow2(B1) if not isH(ops) else None
            if dB2 is None:
                dB2=H_mul(ops,B1)
            return (r,norm(res+[[1,B1-1],[3,1],[1,B2+dB2]]),2*dB2)
    # law C: y 1^a 2 1^m 3 1^N  ->  y 2 1^(m+a) 3 1^(N+2^(m+2)(2^a-1)), steps 2^(m+3)(2^a-1)
    if accel and b==2 and cb==1 and i>=2 and R[i-1][0]==1:
        tl=[list(x) for x in tail]
        m=0; N=0; ok=False
        if tl and tl[0][0]==1: m=tl[0][1]; tl=tl[1:]
        if tl and tl[0]==[3,1]:
            tl=tl[1:]
            if not tl: ok=True
            elif len(tl)==1 and tl[0][0]==1: N=tl[0][1]; ok=True
        if ok:
            a=R[i-1][1]; pre=R[:i-1]
            return (r,norm(pre+[[2,1],[1,m+a],[3,1],[1,N+pow2(m+2+a)-pow2(m+2)]]),pow2(m+3+a)-pow2(m+3))
    # single step, generic
    T=unpack(tail)
    pre=R[:i]+([[b,cb-1]] if cb>1 else [])
    pre=norm(pre)
    if not pre:
        if b==0:
            # rawD: r+6, [0]*(2*ks0)+sum([1]+[0]*2k for ks[1:])+[1] ; ks from original tail digits
            ks=[]
            for d,c in tail:
                if c>10**6 and d!=1: raise OverflowError
                ks+= [(d-1)//2]*c if d!=1 else [('ones',c)]
            # build
            out=[]; first=True
            for k in ks:
                if isinstance(k,tuple):
                    c=k[1]
                    if first: out.append([0,0]); out.append([1,c-1]) if c>1 else None; first=False  # ks0=0 -> no zeros, then [1]*(c-1)
                    else: out.append([1,c])
                else:
                    if first: out.append([0,2*k]); first=False
                    else: out+=[[1,1],[0,2*k]]
            if ks: out.append([1,1])
            return (r+6,norm(out),1)
        return (r+3,norm([[0,b-1],[1,1]]+T),1)
    a=pre[-1][0]; Y=pre[:-1]+([[a,pre[-1][1]-1]] if pre[-1][1]>1 else [])
    if b==0: return (r,norm(Y+[[a+2,1]]+T),1)
    return (r,norm(Y+[[a+1,1],[0,b-1],[1,1]]+T),1)
def flog2(x):
    """floor(log2 x) for x>=1 (int or tower)"""
    if not isH(x): return x.bit_length()-1
    e,c=x.t[0]
    k=e+(c.bit_length()-1)
    while pow2(k)>x: k=k-1
    while pow2(k+1)<=x: k=k+1
    return k
PARTIAL_MIN=10**4
JUMP=True
def _mark(r,R,t):
    """law at R would overshoot budget t (t>=1). Return (r',R',consumed) with 1<=consumed<=t, landing at an
    iteration mark of the chain followed by one plain step, or just one plain step. None -> caller does a plain step."""
    i=len(R)-1
    while i>=0 and R[i][0]%2==1: i-=1
    if i<0: return None
    b,cb=R[i]; tail=R[i+1:]
    onlyones=all(d==1 for d,c in tail); tb=sum(c for d,c in tail)
    spec=None
    if (len(R)>=4 and i==len(R)-4 and b==0 and R[-2]==[3,1] and R[-1][0]==1 and R[-3][0]==1 and R[-3][1]>=64
        and cb%2==1 and i>=2 and R[i-1][0]==1 and R[i-1][1]>=2):
        B1=R[-3][1]; B2=R[-1][1]; L=cb; e=(L-1)//2; X=L+2; n=R[i-1][1]; R_left=R[:i-1]; u=pow2(B1+1)
        pre_ops=pow2(e+3)-2
        def mark(k):
            ops=pre_ops+pow2(e+3)*(pow2(k)-1)
            return [[1,n-2-k],[2,1],[1,k],[X,1],[1,B1-1],[3,1],[1,B2+ops*pow2(B1)]]
        spec=(R_left,pre_ops*u,pow2(e+3)*u,n-1,mark)
    elif b==0 and onlyones and cb%2==0 and i>=2 and R[i-1][0]==1 and R[i-1][1]>=2:
        L=cb; e=L//2; X=2*e+1; n=R[i-1][1]; R_left=R[:i-1]
        def mark(k):
            return [[1,n-2-k],[2,1],[1,k],[X,1],[1,tb+pow2(e+1)-1+pow2(e+1)*(pow2(k)-1)]]
        spec=(R_left,pow2(e+2)-1,pow2(e+2),n-1,mark)
    elif b==2 and cb==1 and i>=2 and R[i-1][0]==1:
        tl=[list(x) for x in tail]; m=0; N=0; ok=False
        if tl and tl[0][0]==1: m=tl[0][1]; tl=tl[1:]
        if tl and tl[0]==[3,1]:
            tl=tl[1:]
            if not tl: ok=True
            elif len(tl)==1 and tl[0][0]==1: N=tl[0][1]; ok=True
        if ok:
            a=R[i-1][1]; R_left=R[:i-1]
            def mark(k):
                return [[1,a-k],[2,1],[1,m+k],[3,1],[1,N+pow2(m+2)*(pow2(k)-1)]]
            spec=(R_left,0,pow2(m+3),a,mark)
    if spec is None: return None
    R_left,pre,c0,n_iter,mark=spec
    if t<pre or (pre==0 and t<c0): return None
    T=t-pre
    k=flog2(T)-flog2(c0)
    if k<0: k=0
    while k>0 and c0*pow2(k)-c0>T: k=k-1
    while c0*pow2(k+1)-c0<=T: k=k+1
    assert k<n_iter
    if k==0 and pre==0: return None
    cons=pre+c0*pow2(k)-c0
    R2=norm([list(x) for x in R_left]+mark(k))
    if cons==t: return r,R2,cons
    x=step(r,R2,accel=False)
    if x is None: return None
    return x[0],x[1],cons+x[2]
def _sig(R): return tuple((d if not isH(d) else 'H', c if (not isH(c) and c<=2) else 'M') for d,c in R)
def run_budget(r,R,t,max_ops=None,first_plain=False,depth=0,stats=None):
    """run exactly t steps or until bigend. returns (r,R,used,bigend_flag,ops)"""
    used=0; ops=0; ev=[]; seen={}
    if first_plain and t is not None and t>0:
        x=step(r,R,accel=False)
        if x is None: return r,R,0,True,0
        r,R,s=x; used+=s; ops+=1
    while t is None or used<t:
        x=step(r,R)
        if x is None: return r,R,used,True,ops
        if t is None or x[2]<=t-used:
            r,R,s=x; used+=s
            if CHAIN:
                jr=_chain_jump(seen,r,R,used,t,stats)
                if jr is not None: R,used=jr; seen.clear()
        else:
            rem=t-used
            y=_mark(r,R,rem) if rem>PARTIAL_MIN else None
            if y is not None:
                r,R,s=y; used+=s
                if JUMP:
                    jr=_try_jump(ev,r,R,used,t,stats)
                    if jr is not None: R,used=jr; ev=[]
            else:
                x=step(r,R,accel=False); r,R,s=x; used+=s
        ops+=1
        if max_ops and ops>max_ops: raise TimeoutError(repr((r,[(d,c if c<10**9 else 'N') for d,c in R[-25:]],len(R))))
    return r,R,used,False,ops
CHAIN=True
def _chain_jump(seen,r,R,used,t,stats):
    """shape repeats with constant / doubling count deltas (and doubling or constant step deltas): jump k periods."""
    if any(isH(d) for d,c in R): return None
    sig=(r,_sig(R)); cur=[c for d,c in R]
    if sig not in seen:
        seen[sig]=(cur,used,None,None); return None
    prev,pu,D1,U1=seen[sig]
    D2=[a-b for a,b in zip(cur,prev)]; U2=used-pu
    seen[sig]=(cur,used,D2,U2)
    if D1 is None or all(d==0 for d in D2): return None
    kinds=[]
    for a,b in zip(D1,D2):
        if a==b: kinds.append('c')
        elif a!=0 and b==2*a: kinds.append('g')
        else: return None
    if U1==U2: uk='c'
    elif U1!=0 and U2==2*U1: uk='g'
    else: return None
    ks=[]
    for c,d,kd in zip(cur,D2,kinds):
        if kd=='c' and d<0:
            if isH(d) or isH(c): return None
            ks.append((c-3)//(-d))
    if not ks: return None
    k=min(ks)
    if t is not None:
        rem=t-used
        # next k periods consume U2*k (const) or U2*(2^(k+1)-2) (doubling); keep a period of slack
        if uk=='c':
            kk=rem//U2-2 if not isH(rem) and not isH(U2) else None
            if kk is None: return None
        else:
            if rem<U2: return None
            kk=flog2(rem)-flog2(U2)-2
        k=min(k,kk)
    if not (k>=2): return None
    newR=[]
    for (d,c),dd,kd in zip(R,D2,kinds):
        newR.append([d,c+k*dd] if kd=='c' else [d,c+dd*(pow2(k+1)-2)])
    du=U2*k if uk=='c' else U2*(pow2(k+1)-2)
    if stats is not None: stats.append(('chain',k))
    return norm(newR),used+du
def _try_jump(ev,r,R,used,t,stats):
    """record a descent level; if the last three levels are self-similar, jump ahead. returns (R,used) or None"""
    sig=(r,_sig(R)); cur=[c for d,c in R]
    ev.append((sig,cur,used))
    if len(ev)>3: ev.pop(0)
    if len(ev)<3: return None
    (s0,c0_,u0),(s1,c1,u1),(s2,c2,u2)=ev
    if not (s0==s1==s2): return None
    D1=[a-b for a,b in zip(c1,c0_)]; D2=[a-b for a,b in zip(c2,c1)]
    U1=u1-u0; U2=u2-u1
    kinds=[]
    for a,b in zip(D1,D2):
        if a==b: kinds.append('c')
        elif b!=0 and a==2*b: kinds.append('h')
        elif a!=0 and b==2*a: kinds.append('g')
        else: return None
    if not (U2!=0 and U1==2*U2): return None
    # bound L
    Ls=[]
    for c,d,kd in zip(c2,D2,kinds):
        if kd=='c' and d<0:
            if isH(d): return None
            Ls.append((c-3)//(-d))
        if kd=='h':
            Ls.append(_tz(d))
    Ls.append(_tz(U2))
    # leading-ones run of the remaining budget, relative to the per-level consumption scale
    rem=t-used
    Ls.append(_lead_ones_room(rem,U2))
    L=min(Ls)-2
    if not (L>=2): return None
    newR=[]
    for (d,c),dd,kd in zip(R,D2,kinds):
        if kd=='c': newR.append([d,c+L*dd])
        elif kd=='h': newR.append([d,c+dd-_shr(dd,L)])   # dd/2+dd/4+...+dd/2^L
        else: newR.append([d,c+dd*(pow2(L+1)-2)])
    newused=used+U2-_shr(U2,L)
    if stats is not None: stats.append(L)
    return norm(newR),newused
def _tz(x):
    """number of trailing zero bits (x != 0)."""
    if not isH(x):
        x=abs(x); return (x & -x).bit_length()-1
    e,c=x.t[-1]
    if isH(e): return e
    return e+((abs(c) & -abs(c)).bit_length()-1)
def _shr(x,L):
    """exact x / 2^L (x divisible by 2^L)"""
    if not isH(x):
        assert x % (1<<L)==0 if not isH(L) and L<10**7 else True
        return x>>L if not isH(L) else 0
    return H.make([(e-L,c) for e,c in x.t])
def _lead_ones_room(rem,U):
    """levels j=1..L consume U/2,...,U/2^L; valid while rem >= U - U/2^L (leading 1-bits of the budget)."""
    if rem>=U: return 0
    gap=U-rem
    return flog2(U)-flog2(gap)-1

def partial(r,R,t,depth=0):
    """exact state after t steps when the law at R would overshoot. None if no partial form known."""
    if depth>50000: raise RecursionError('partial depth')
    i=len(R)-1
    while i>=0 and R[i][0]%2==1: i-=1
    if i<0: return None
    b,cb=R[i]; tail=R[i+1:]
    onlyones=all(d==1 for d,c in tail); tb=sum(c for d,c in tail)
    # E3: y 1^n 0^(2e+1) 1^B1 3 1^B2
    if (len(R)>=4 and i==len(R)-4 and b==0 and R[-2]==[3,1] and R[-1][0]==1 and R[-3][0]==1 and R[-3][1]>=64
        and cb%2==1 and i>=2 and R[i-1][0]==1 and R[i-1][1]>=2):
        B1=R[-3][1]; B2=R[-1][1]; L=cb; e=(L-1)//2; X=L+2; n=R[i-1][1]
        R_left=R[:i-1]; u=pow2(B1+1)
        pre_ops=pow2(e+3)-2
        def mark(k):
            ops=pre_ops+pow2(e+3)*(pow2(k)-1)
            return n-2-k, [[2,1],[1,k],[X,1],[1,B1-1],[3,1],[1,B2+ops*pow2(B1)]]
        return _chain(r,R_left,t,pre_ops*u,R,pow2(e+3)*u,n-1,mark,depth)
    if b==0 and onlyones and cb%2==0 and i>=2 and R[i-1][0]==1 and R[i-1][1]>=2:
        # law B: y 1^n 0^(2e) 1^tb
        L=cb; e=L//2; X=2*e+1; n=R[i-1][1]; R_left=R[:i-1]
        def mark(k):
            return n-2-k, [[2,1],[1,k],[X,1],[1,tb+pow2(e+1)-1+pow2(e+1)*(pow2(k)-1)]]
        return _chain(r,R_left,t,pow2(e+2)-1,R,pow2(e+2),n-1,mark,depth)
    if b==2 and cb==1 and i>=2 and R[i-1][0]==1:
        tl=[list(x) for x in tail]; m=0; N=0; ok=False
        if tl and tl[0][0]==1: m=tl[0][1]; tl=tl[1:]
        if tl and tl[0]==[3,1]:
            tl=tl[1:]
            if not tl: ok=True
            elif len(tl)==1 and tl[0][0]==1: N=tl[0][1]; ok=True
        if ok:
            a=R[i-1][1]; R_left=R[:i-1]
            def mark(k):
                return a-k, [[2,1],[1,m+k],[3,1],[1,N+pow2(m+2)*(pow2(k)-1)]]
            # no prelude: pre_cost 0 ; iteration j costs 2^(m+3+j)
            if True:
                T=t; c0=pow2(m+3)
                k=flog2(T)-flog2(c0)
                if k<0: k=0
                while k>0 and c0*pow2(k)-c0>T: k=k-1
                while c0*pow2(k+1)-c0<=T: k=k+1
                done=c0*pow2(k)-c0; t2=T-done; ones,rest=mark(k)
                if t2==0: return r,norm(R_left+[[1,ones]]+rest)
                red=norm(R_left+[[1,1]]+rest)
                r2,R2,uu,big,_=run_budget(r,red,t2,first_plain=True,depth=depth+1)
                assert uu==t2 and not big
                rest2=_split_left(R2,R_left)
                return r2,norm([list(x) for x in R_left]+([[1,ones-1]] if ones>1 else [])+rest2)
    return None
