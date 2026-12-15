"""Checked F1 table: for random macro states on token-structured tapes, one macro2 step (rule or gap) changes T only by
rewriting/deleting inside the first two tokens of T and prepending a prefix P made of tokens (words W_n, half-words H_p, front X).
Reports, per (kind, rule-or-gap), the max number of leading tokens of T touched and whether P parsed into tokens."""
import random,collections,re
import macro2, full
from macro import Gap,cfg
W=lambda n:'00'+'10'*n
H=lambda p:'0'+'10'*p
X='0010110'
def toks(T):
    out=[]; i=0
    while i<len(T):
        m=re.match(r'0010110(?:10)*|00(?:10)+|0(?:10)*|1(?:10)*',T[i:])
        if not m or m.end()==0: return None
        out.append(T[i:i+m.end()]); i+=m.end()
    return out
random.seed(11); R=collections.Counter(); MAXT=collections.Counter(); BAD=[]
for trial in range(60000):
    seq=[]
    if random.random()<0.3: seq.append(X+'10'*random.randint(0,5))
    for _ in range(random.randint(1,5)):
        u=random.random()
        if u<0.75: seq.append(W(random.randint(1,12)))
        else:
            seq.append(W(2)); seq.append(H(random.randint(1,9)))
    T=''.join(seq)+W(1)
    kind=random.choice(['C','PC','Aw','Dp','Yg','Xw'])
    if kind=='Xw': T='1'+T[1:] if T.startswith('0') else T   # Xw faces a 1 (rest of X)
    ds=[random.randint(0,6) for _ in range(random.randint(1,7))]; r=3*random.randint(1,8)
    st=(kind,r,ds,T)
    try: nx=macro2.step(st); how='rule'
    except Gap:
        try: nx=full.tm_to_C(cfg(*st),maxs=100000); how='gap'
        except full.Halt: R[(kind,'HALT')]+=1; continue
        if nx is None: R[(kind,'noC')]+=1; continue
    except Exception as e: R[(kind,'EXC')]+=1; continue
    T2=nx[3].rstrip('0'); T1=T
    tk=toks(T1)
    if tk is None: R[(kind,'unparsable_input')]+=1; continue
    # smallest k such that tokens k.. of T are an unchanged suffix of T2
    k=None
    for kk in range(len(tk)+1):
        suf=''.join(tk[kk:]).rstrip('0')
        if T2.endswith(suf) and (kk==len(tk) or True):
            k=kk; P=T2[:len(T2)-len(suf)]; break
    ptoks=toks(P) if P else []
    if ptoks is None and P and toks(P+'0') is not None: ptoks=toks(P+'0')
    key=(kind,how)
    R[key]+=1; MAXT[key]=max(MAXT[key],k)
    if k>2 or ptoks is None:
        if len(BAD)<8: BAD.append((kind,how,T1[:40],'->',T2[:40],k,P[:30]))
        R[(kind,how,'VIOLATION')]+=1
for k in sorted(R,key=str): print(k,R[k],'max leading tokens touched:',MAXT.get(k[:2]) if len(k)==2 else '')
for b in BAD: print(b)
