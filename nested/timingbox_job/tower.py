"""Exact big numbers of the form sum c_i * 2^(E_i), E_i int or tower number. Used when plain ints would be too big."""
LIM=1<<16   # plain-int exponents below this are expanded into Python ints
def isH(x): return isinstance(x,H)
def sub(a,b): return a-b
def sign(x):
    if isH(x): return x.sign()
    return (x>0)-(x<0)
def cmp(a,b): return sign(a-b)
def small(x,bound):
    """x is an int with |x|<=bound ?"""
    return (not isH(x)) and abs(x)<=bound
class H:
    __slots__=('t',)   # list of [exp,coeff] sorted by exp descending; exps pairwise 'far apart'
    def __init__(self,terms): self.t=terms
    @staticmethod
    def make(terms):
        # group exponents by their non-constant part; merge within groups; collapse to int if possible
        groups={}
        for e,c in terms:
            if c==0: continue
            if isH(e):
                k,off=_split(e)
            else:
                k,off=None,e
            g=groups.get(k)
            if g is None: groups[k]=[(off,c)]
            else: g.append((off,c))
        out=[]
        for k,lst in groups.items():
            for off,c in _merge(lst,k is None):
                out.append([_join(k,off),c])
        if all((not isH(e)) for e,c in out):
            if all(e<LIM*4 for e,c in out): return sum(c<<e for e,c in out)
        if len(groups)>1: out=_crossmerge(out)
        if not out: return 0
        if all((not isH(e)) for e,c in out):
            if all(e<LIM*4 for e,c in out): return sum(c<<e for e,c in out)
        return H._sorted(out)
    @staticmethod
    def _sorted(out):
        import functools
        out.sort(key=functools.cmp_to_key(lambda a,b: _cmpexp(b[0],a[0])))
        return H(out)
    def terms(self): return [(e,c) for e,c in self.t]
    def sign(self): return (self.t[0][1]>0)-(self.t[0][1]<0) if self.t else 0
    def __add__(self,o):
        ot=o.terms() if isH(o) else [(0,o)]
        return H.make(self.terms()+ot)
    __radd__=__add__
    def __neg__(self): return H([[e,-c] for e,c in self.t])
    def __sub__(self,o): return self+(-o)
    def __rsub__(self,o): return (-self)+o
    def __mul__(self,k):
        if isH(k):
            return H.make([(e1+e2,c1*c2) for e1,c1 in self.t for e2,c2 in k.t])
        return H.make([(e,c*k) for e,c in self.t])
    __rmul__=__mul__
    def __mod__(self,m):
        assert m==2
        return sum(c for e,c in self.t if (not isH(e)) and e==0)%2
    def __floordiv__(self,m):
        assert m==2
        ts=[]
        for e,c in self.t:
            if (not isH(e)) and e==0: ts.append((0,c//2))
            else: ts.append((e-1,c))
        return H.make(ts)
    def __lt__(self,o): return sign(self-o)<0
    def __le__(self,o): return sign(self-o)<=0
    def __gt__(self,o): return sign(self-o)>0
    def __ge__(self,o): return sign(self-o)>=0
    def __eq__(self,o): return sign(self-o)==0
    def __ne__(self,o): return sign(self-o)!=0
    def __hash__(self): return hash(_ekey(self))
    def __bool__(self): return self.sign()!=0
    def __index__(self): raise OverflowError('tower number used as index')
    def bit_length(self): return self.desc()
    def desc(self):
        parts=[]
        for e,c in self.t[:3]:
            es=e.desc() if isH(e) else str(e)
            parts.append(('' if c==1 else ('-' if c==-1 else str(c)+'*'))+'2^('+es+')')
        return ' + '.join(parts)+(' + ...' if len(self.t)>3 else '')
    def __repr__(self): return 'H['+self.desc()+']'
def _ekey(e):
    if not isH(e): return e
    return ('H',)+tuple((_ekey(x),c) for x,c in e.t)
def _split(e):
    """H exponent -> (key of non-constant part, constant int offset)"""
    nc=[]; off=0
    for x,c in e.t:
        if (not isH(x)) and x==0: off+=c
        else: nc.append((x,c))
    return (tuple((_ekey(x),c) for x,c in nc), tuple(nc)), off
def _join(k,off):
    if k is None: return off
    key,nc=k
    t=[[x,c] for x,c in nc]
    if off: t.append([0,off])
    return H(t)
def _merge(lst,isint):
    """lst of (int offset, int coeff), same group. merge close offsets; pull factors of 2 into the offset
    (except the plain-integer term: int group, offset 0)."""
    lst=sorted(lst)
    while True:
        res=[]
        for off,c in lst:
            if c==0: continue
            if res:
                o0,c0=res[-1]
                d=off-o0
                if d<=max(c0.bit_length(),c.bit_length())+64:
                    res[-1]=(o0,c0+(c<<d)); continue
            res.append((off,c))
        out=[]
        for off,c in res:
            if c==0: continue
            if not (isint and off==0):
                tz=(c & -c).bit_length()-1
                if tz>0: c>>=tz; off+=tz
            out.append((off,c))
        out.sort()
        if out==lst: return out
        lst=out
def _crossmerge(out):
    """merge terms from different groups whose exponents differ by a small int (value-equal reps included)"""
    import functools
    out=[[e,c] for e,c in out if c!=0]
    while True:
        out.sort(key=functools.cmp_to_key(lambda a,b: _cmpexp(a[0],b[0])))   # ascending
        changed=False; res=[]
        for e,c in out:
            if res:
                e0,c0=res[-1]
                d=e-e0
                if (not isH(d)) and abs(d)<=max(c0.bit_length(),c.bit_length())+64:
                    if d<0: e0,c0,c,d=e,c,c0,-d
                    nc=c0+(c<<d)
                    if nc==0: res.pop()
                    else:
                        tz=(nc & -nc).bit_length()-1
                        res[-1]=[e0+tz if tz else e0, nc>>tz]
                    changed=True; continue
            res.append([e,c])
        out=res
        if not changed: return out
def _cmpexp(a,b):
    """compare two exponents (int or H) exactly"""
    if not isH(a) and not isH(b): return (a>b)-(a<b)
    return sign(a-b)
def pow2(x):
    if not isH(x) and x<LIM*4: return 1<<x
    return H.make([(x,1)])
if __name__=='__main__':
    import random
    random.seed(1); bad=0
    # check against plain ints on moderately large values (force H by LIM games)
    for it in range(2000):
        a=random.randint(0,10**6); b=random.randint(0,10**6)
        X=pow2(LIM*4+a)+random.randint(-5,5); Y=pow2(LIM*4+b)-random.randint(-5,5)
        x=(1<<(LIM*4+a))+0; 
        # compare ordering and parity
        vx=(1<<(LIM*4+a)); vy=(1<<(LIM*4+b))
        if ((X<Y)!=( (vx+(X-pow2(LIM*4+a)) ) < (vy+(Y-pow2(LIM*4+b))) )): bad+=1
    T=pow2(pow2(2**20))
    print('T',T, 'T-1 parity',(T-1)%2, '(T+3)//2',(T+3)//2, 'T>2^999999',T>pow2(999999))
    print('T+T',T+T,'T-T',T-T, 'cmp', pow2(pow2(2**20)+1) > T, (T-1)<T)
    print('bad',bad)
