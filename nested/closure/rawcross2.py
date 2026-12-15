"""Raw-TM cross-check of the front closure: for every (front, continuation 0..2 words, tail) case of fcexact, the macro C->C transition
(or C -> X-front nest) is reproduced by the independent raw simulator from rawcross.py: the next macro C config appears exactly, no halt."""
import sys,collections,pickle
sys.argv=['x','4']
import rawcross as rc
import frontclose as fc; fc.K=4
from full import fstep
from multiprocessing import Pool
X=fc.X
seen=sorted(pickle.load(open('extra_seeds_fixed.pkl','rb')))
def one(r0,tl,T):
    st=('C',r0,list(tl),T)
    if st[3].startswith(X) and all(d%2 for d in st[2]) and r0%6==0: return 'nest'
    for it in range(2000):
        st=fstep(st)
        if st[0]=='C': break
    L,R=rc.Ccfg(r0,tl,T); tape=list(L+R+'0'*3000); pos=len(L); s='D'
    L2,R2=rc.Ccfg(st[1],st[2],st[3])
    for n in range(500000):
        if s=='D' and n>0 and ''.join(tape[:pos]).lstrip('0')==L2 and ''.join(tape[pos:]).rstrip('0')==R2.rstrip('0'): return 'ok'
        if pos<0: tape.insert(0,'0'); pos=0
        tr=rc.TR[s,int(tape[pos])]
        if tr is None: return 'RAWHALT'
        w,d,ns=tr; tape[pos]=str(w); pos+=d; s=ns
    return 'notfound'
def job(f):
    R=collections.Counter(); fs=fc.unruns(f)
    for cont in fc.CONT:
        for r0,tl in fc.TAILS: R[one(r0,tl,fs+cont)]+=1
    return R
if __name__=='__main__':
    T=collections.Counter()
    with Pool(4) as p:
        for r in p.imap_unordered(job,seen,chunksize=2): T.update(r)
    print(dict(T))
