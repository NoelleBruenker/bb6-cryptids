import sys,collections,random
sys.argv=['x','12','4','10','1','14']
import a2tree5 as a
from full import fstep, Halt
from macro import step, Gap
def rleT(T):
    T=T.rstrip('0'); out=[]
    i=0
    while i<len(T):
        if T.startswith('10',i):
            k=0
            while T.startswith('10',i): i+=2; k+=1
            out.append(('A',k))
        else:
            c=T[i]; k=0
            while i<len(T) and T[i]==c and not (c=='1' and T.startswith('10',i)) and not (c=='0' and False): 
                if c=='0' and T.startswith('10',i+1) and False: break
                i+=1; k+=1
                if c=='1' and T.startswith('10',i): break
            out.append((c,k))
    return out
def rleD(ds):
    out=[]
    for d in ds:
        if out and out[-1][0]==d: out[-1][1]+=1
        else: out.append([d,1])
    return [tuple(x) for x in out]
def shape(st):
    return (st[0],st[1],tuple(rleD(st[2])),tuple(rleT(st[3])))
def traj(j,h,ws):
    pre,xend=a.build(h,ws); T=pre+a.FILL; st=('C',3,[0]*(2*j+1),T); n0=len(T); lim=len(pre); prev=0; seq=[]
    try:
        for it in range(3000):
            cons=n0-len(st[3])
            if prev+14>lim: return 'need',seq
            if cons+14>lim and not (it>0 and len(st[2])>=4 and cons>xend+2): return 'need',seq
            prev=cons
            seq.append(shape(st))
            if it>0 and cons>xend+2 and len(st[2])>=4:
                T2=st[3].rstrip('0'); body=T2[7:] if T2.startswith('0010110') else T2
                return ('S1bad' if '11' in body else 'ok'),seq
            st=fstep(st)
    except Halt: return 'HALT',seq
    return 'long',seq
def flat(x):
    if isinstance(x,(tuple,list)):
        out=[]; sk=[]
        for y in x:
            f,s=flat(y); out+=f; sk.append(s)
        return out,tuple(sk)
    if isinstance(x,int): return [x],'#'
    return [],x
def affine_ok(seqs):
    L=len(seqs[0])
    if any(len(s)!=L for s in seqs): return 'len'
    for i in range(L):
        fs=[flat(s[i]) for s in seqs]
        if any(f[1]!=fs[0][1] for f in fs): return 'skel'
        nums=[f[0] for f in fs]
        for col in zip(*nums):
            b=col[1]-col[0]
            if any(col[t]!=col[0]+b*t for t in range(len(col))): return 'nonaffine'
            if b<0: return 'neg'
        if _STRICT:
            e=_strict(fs and [s[i] for s in seqs])
            if e: return e
    return 'ok'
import os as _os
_STRICT=bool(_os.environ.get('STRICT'))
def _strict(states):
    # guard-safety of growing fields (see PROOF_OUTLINE_A1.md 3c). states: shapes at t=1..4
    a,b=states[0],states[1]
    if not isinstance(a,tuple) or len(a)!=4: return None
    s=b[1]-a[1]
    if s>0 and (s%6 or a[1]<9): return 'strict_r'
    D0=a[2]; D1=b[2]
    for (d0,c0),(d1,c1) in zip(D0,D1):
        if d1-d0>0 and (d1-d0)%2: return 'strict_dpar'
    # guards read: last two entries of pre (pre = list up to its last even digit), whether len(pre) >= 1, 2, 3, len(ds) >= 4, ds[-1].
    lp=max([i for i,(d,c) in enumerate(D0) if d%2==0],default=-1)   # index of last even run = end of pre
    L0=sum(c for d,c in D0); L1=sum(c for d,c in D1)
    if L1>L0 and L0<4: return 'strict_dlen'
    if lp>=0:
        P0=sum(c for d,c in D0[:lp+1]); P1=sum(c for d,c in D1[:lp+1])
        if P1>P0 and P0<3 : return 'strict_pre'
        if D1[lp][1]>D0[lp][1] and D0[lp][1]<2: return 'strict_prelast'
    if D0 and D1[-1][1]>D0[-1][1] and D0[-1][1]<2: return 'strict_last'
    for ((k0,n0),c0),((k1,n1),c1) in zip(a[3],b[3]):
        sn=n1-n0
        if sn>0:
            if k0 in ('A','W') and sn%3: return 'strict_Tmod'
            if n0<int(_os.environ.get('TMIN','6')): return 'strict_Tsmall_%s'%k0
        if c1-c0>0 and c0<2: return 'strict_Tcnt'
    return None
W=lambda n:'00'+'10'*n
def pump_accel(st):
    # proved pump lemma: C(Y+[m,0], W3 W2^k R) -> C(Y+[m+2k,0], W3 R)
    if st[0]=='C' and len(st[2])>=2 and st[2][-1]==0 and st[3].startswith(W(3)+W(2)):
        T=st[3][len(W(3)):]; k=0
        while T.startswith(W(2)) and not T.startswith(W(2)+'10'): 
            # W2 followed by '00' (next word) or end
            T=T[len(W(2)):]; k+=1
        if k>0:
            ds=st[2][:-2]+[st[2][-2]+2*k,0]
            return ('C',st[1],ds,W(3)+T)
    return None
def aw_accel(st):
    # Aw rule (Lean-proved) for n=2, iterated: Aw(ds, W2^k R) -> Aw(ds+[1]^k, R), each W2 followed by '0' or the end
    if st[0]!='Aw' or not _os.environ.get('MACRO2'): return None
    T=st[3]; k=0
    while T.startswith(W(2)) and not T[6:7]=='1': T=T[6:]; k+=1
    if k<2: return None
    return ('Aw',st[1],st[2]+[1]*k,T)
def arun_accel(st):
    # Lean HwRules2.aw_arun: Aw(ds, (101010)^k R) -> Aw(ds+[0]^(2k), R), any R
    if st[0]!='Aw' or not _os.environ.get('MACRO2'): return None
    T=st[3]; k=0
    while T.startswith('101010'): T=T[6:]; k+=1
    if k<1: return None
    return ('Aw',st[1],st[2]+[0]*(2*k),T)
def traj2(j,h,ws):
    pre,xend=a.build(h,ws); T=pre+a.FILL; st=('C',3,[0]*(2*j+1),T); n0=len(T); lim=len(pre); prev=0; seq=[]
    try:
        for it in range(3000):
            cons=n0-len(st[3])
            if prev+14>lim: return 'need',seq
            if cons+14>lim and not (it>0 and len(st[2])>=4 and cons>xend+2): return 'need',seq
            prev=cons
            seq.append(shape(st))
            if it>0 and cons>xend+2 and len(st[2])>=4:
                T2=st[3].rstrip('0'); body=T2[7:] if T2.startswith('0010110') else T2
                return ('S1bad' if '11' in body else 'ok'),seq
            p=pump_accel(st) or aw_accel(st) or arun_accel(st)
            st = p if p else fstep(st)
    except Halt: return 'HALT',seq
    return 'long',seq
def rleT2(T):
    r=rleT(T); out=[]
    i=0
    # group pairs (('0',2),('A',n)) = W_n, then RLE identical consecutive groups
    toks=[]
    while i<len(r):
        if i+1<len(r) and r[i]==('0',2) and r[i+1][0]=='A': toks.append(('W',r[i+1][1])); i+=2
        else: toks.append(r[i]); i+=1
    for t in toks:
        if out and out[-1][0]==t and t==('W',2): out[-1][1]+=1
        else: out.append([t,1])
    return [tuple(x) for x in out]
def shape(st):
    return (st[0],st[1],tuple(rleD(st[2])),tuple(rleT2(st[3])))
