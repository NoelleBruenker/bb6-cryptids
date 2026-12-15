# For every gap met in the exact closure (fcexact, 0..2 words) and in the 3-word closure sample, measure the right excursion
# beyond the first token of T (half-word 0(10)^h, word 00(10)^n, or X), and the step count minus 4*(token length).
import gaploc, full, collections, re, sys
import frontclose as fc; fc.K=4
from macro import step,Gap,cfg
import fcexact, itertools
X=fc.X
orig=gaploc.tm_to_C
def firsttok(T):
    for pat in (r'0010110(?:10)*', r'00(?:10)+', r'0(?:10)*', r'1'):
        m=re.match(pat,T)
        if m: return m.end(),pat
    return 0,'?'
M=collections.defaultdict(lambda:[0,0,0]); ex={}
CONTS=fc.CONT if len(sys.argv)<2 else [''.join(fc.W(n) for n in ws)+fc.W(1) for ws in itertools.product(range(1,9),repeat=3)]
for f in sorted(fcexact.seen):
    fs=fc.unruns(f)
    for cont in CONTS:
        T=fs+cont
        for r0,tl in fc.TAILS[:8]:
            st=('C',r0,list(tl),T)
            for it in range(2000):
                if st[0]=='C' and st[3].startswith(X) and all(d%2 for d in st[2]) and st[1]%6==0: break
                try: nx=step(st)
                except Gap as g:
                    gaploc.STAT.clear(); nx=orig(cfg(*st)); v=list(gaploc.STAT.values())[0]
                    L,pat=firsttok(st[3]); Tt=st[3]; ends=[]; p=0
                    while p<len(Tt) and len(ends)<8:
                        q,_=firsttok(Tt[p:]); 
                        if q==0: q=1
                        p+=q; ends.append(p)
                    ktok=next((i+1 for i,e in enumerate(ends) if v[2]<=e+10),99)
                    key=(st[0],pat,'tokens_read',ktok)
                    m=M[key]; beyond=v[2]-L
                    if beyond>m[0]: m[0]=beyond; ex[key]=(st[3][:40],v)
                    m[1]=max(m[1],v[0]-2*L); m[2]+=1
                if nx[0]=='C' and it>0: break
                st=nx
for k,v in M.items(): print(k,'max right beyond first token',v[0],'max steps-2*toklen',v[1],'count',v[2],ex.get(k))
