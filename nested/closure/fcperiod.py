# Size periodicity of the front automaton. For a front f in the closed set and a continuation (0..2 words + W1, exact end),
# shifting any one A-run of size >= TH in the front, or any continuation word of size >= TH, by -3 must give the
# "same" transition: same branch sequence (state kinds), and output front equal up to the same -3 shift of runs whose size changed.
# We compare the sequence of macro-state kinds and the output front, with sizes >= TH-3 reduced mod 3 to a class tag.
import collections,pickle,itertools,sys
import frontclose as fc
fc.K=4
from macro import step,Gap,cfg
import full
from multiprocessing import Pool
TH=int(sys.argv[1]) if len(sys.argv)>1 else 9
CT=int(sys.argv[2]) if len(sys.argv)>2 else TH-5
X=fc.X; W=fc.W
seen=pickle.load(open('extra_seeds_fixed.pkl','rb'))
def cls(fr): return tuple((t,k if k<CT else ('big',k%3)) for t,k in fr)
def run(T,r0,tl):
    st=('C',r0,list(tl),T); kinds=[]
    for it in range(2000):
        if st[0]=='C' and st[3].startswith(X) and all(d%2 for d in st[2]) and st[1]%6==0: return ('XNEST',)
        try: nx=step(st)
        except Gap:
            try: nx=full.tm_to_C(cfg(*st),maxs=20000)
            except full.Halt: return ('HALT',)
            kinds.append('gap')
        kinds.append(nx[0])
        if nx[0]=='C' and it>0: return (tuple(kinds),cls(fc.front_of(nx[3])),len(nx[2])-len(tl)>=0)
        st=nx
    return ('long',)
def job(f):
    bad=[]; n=0
    for ws in [()]+[(a,) for a in range(1,14)]+[(a,b) for a in range(1,14) for b in range(1,14)]:
        for r0,tl in fc.TAILS:
            base=run(fc.unruns(f)+''.join(W(w) for w in ws)+W(1),r0,tl)
            # shifts in front
            for i,(t,k) in enumerate(f):
                if t=='A' and k>=TH:
                    g=list(f); g[i]=('A',k-3); n+=1
                    o=run(fc.unruns(tuple(g))+''.join(W(w) for w in ws)+W(1),r0,tl)
                    if o!=base: bad.append(('front',f,i,ws,r0,tl,base,o))
            for i,w in enumerate(ws):
                if w>=TH:
                    v=list(ws); v[i]=w-3; n+=1
                    o=run(fc.unruns(f)+''.join(W(x) for x in v)+W(1),r0,tl)
                    if o!=base: bad.append(('cont',f,i,ws,r0,tl,base,o))
    return n,bad
if __name__=='__main__':
    N=0; B=[]
    with Pool(4) as p:
        for n,b in p.imap_unordered(job,sorted(seen),chunksize=2): N+=n; B+=b
    print('comparisons',N,'mismatches',len(B))
    for b in B[:10]: print(b)
