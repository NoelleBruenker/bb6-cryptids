"""Independent cross-check of window leaves: for each leaf (j,h,ws), run the macro trajectory (fstep) to its verdict state,
then run the RAW TM (only the transition table, own simulator) from the same start tape and check that every macro C state
of the trajectory appears, in order, as an exact raw configuration (same left encoding, head position, and tape to the right),
and that the raw TM doesn't halt before the last one."""
import sys,random,collections
from multiprocessing import Pool
M="1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD---"
TR={}
for i,s in enumerate(M.split('_')):
    for b in (0,1):
        t=s[3*b:3*b+3]; TR["ABCDEF"[i],b]=None if t[2]=='-' else (int(t[0]),1 if t[1]=='R' else -1,t[2])
def enc_ds(ds): return ''.join('0'+'1'*(3*d+2) for d in ds)
def Ccfg(r,ds,T): return '1'*r+enc_ds(ds), '0'+T     # state D, head on the '0' after the encoding
_N=int(sys.argv[1]); sys.argv=["x","12","4","10","1","14"]
import period, cert
from full import fstep
def macroCs(j,h,ws):
    pre,xend=cert.a.build(h,ws); T=pre+cert.a.FILL
    v,seq=cert.traj(j,h,ws)            # shapes only; recompute states directly instead
    st=('C',3,[0]*(2*j+1),T); Cs=[(3,[0]*(2*j+1),T)]
    for k in range(len(seq)-1):
        st=fstep(st)
        if st[0]=='C': Cs.append((st[1],st[2],st[3]))
    return T,Cs
def rawcheck(j,h,ws):
    T,Cs=macroCs(j,h,ws)
    L,R=Ccfg(*Cs[0]); tape=list(L+R+'0'*4000); pos=len(L); st='D'; idx=1
    for n in range(2_000_000):
        if idx>=len(Cs): return 'ok',len(Cs)
        r,ds,TT=Cs[idx]
        if st=='D':
            L2,R2=Ccfg(r,ds,TT)
            left=''.join(tape[:pos]).lstrip('0')
            if left==L2 and ''.join(tape[pos:pos+len(R2)+8]).rstrip('0')==R2.rstrip('0') and ''.join(tape[pos+len(R2):]).strip('0')=='' : idx+=1; continue
        if pos<0: tape.insert(0,'0'); pos=0
        if pos>=len(tape)-2: tape+=['0']*1000
        tr=TR[st,int(tape[pos])]
        if tr is None: return 'RAWHALT',idx
        w,d,ns=tr; tape[pos]=str(w); pos+=d; st=ns
    return 'notfound',idx
def job(a):
    j,h,ws=a
    try: return rawcheck(j,h,ws)[0]
    except Exception as e: return 'EXC'
if __name__=='__main__':
    random.seed(1); jobs=[]
    for j in (0,1,2):
        for h in range(6):
            L=period.leaves(j,h); random.shuffle(L)
            jobs+= [(j,h,ws) for ws,v in L[:_N]]
    R=collections.Counter()
    with Pool(4) as p:
        for r in p.imap_unordered(job,jobs,chunksize=8): R[r]+=1
    print(len(jobs),'leaves',dict(R))
