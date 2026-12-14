"""CTL with exact windows near the head and structured tails (small NFAs), explored from the blank start."""
import sys, collections
M="1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD---"
TR={}
for i,s in enumerate(M.split('_')):
    for b in (0,1):
        t=s[3*b:3*b+3]; TR["ABCDEF"[i],b]=None if t[2]=='-' else (int(t[0]),t[1],t[2])
TOPFALL=False
class NFA:
    """streams read outward; edges q -x-> q'; acc: states that accept blank (all 0s) from here"""
    def __init__(self, edges, acc):
        self.out=collections.defaultdict(list); self.inn=collections.defaultdict(list)
        for q,x,q2 in edges: self.out[q].append((x,q2)); self.inn[(q2,x)].append(q)
        self.acc=set(acc)
    def pops(self,q):
        r=list(self.out[q])
        if q in self.acc: r.append((0,q))   # blank continues as blank
        return r
    def pushes(self,q,x):
        r=list(self.inn[(q,x)])
        if x==0 and q in self.acc: r.append(q)  # pushing 0 onto blank-accepting... only valid if q accepts blank AND the stream is blank; approximate
        return r
def tok_nfa(tokens):
    """(t1|t2|...)* then blank; states: 'S' start of token, (ti,j) inside token"""
    edges=[]; 
    for ti,t in enumerate(tokens):
        prev='S'
        for j,ch in enumerate(t):
            nxt='S' if j==len(t)-1 else (ti,j+1)
            edges.append((prev,int(ch),nxt)); prev=nxt
    return NFA(edges,['S'])
def digits_left_nfa():
    # outward from head: (1^(3d+2) 0)* 1^(3m+3) blank   ; states: ('d',i) count ones mod 3 in a digit block, ('r',i) in raw block
    E=[]
    # start state 'S': at a block start: either digit block or raw block
    # digit block: 1 1 (1 1 1)* then 0 -> S
    E+= [('S',1,'d1'),('d1',1,'d2'),('d2',0,'S'),('d2',1,'d3'),('d3',1,'d4'),('d4',1,'d2')]
    # raw block: (111)+ then blank
    E+= [('S',1,'r1'),('r1',1,'r2'),('r2',1,'R'),('R',1,'r1')]
    return NFA(E,['R'])
def explore(K, Lnfa, Rnfa, qL0, qR0, start_state='A', limit=2_000_000):
    start=(start_state,(0,)*K,qL0,(0,)*K,qR0)
    seen={start}; stack=[start]; fails=collections.Counter(); halts=[]
    parent={start:None}
    while stack:
        c=stack.pop(); st,L,qL,R,qR=c
        x=R[0]; tr=TR[st,x]
        if tr is None:
            halts.append(c); continue
        w,d,ns=tr
        succ=[]
        if d=='R':
            e=L[-1]; nL=(w,)+L[:-1]
            pl=Lnfa.pushes(qL,e)
            if not pl: fails[('pushL',qL,e)]+=1
            for qL2 in pl:
                for y,qR2 in Rnfa.pops(qR):
                    succ.append((ns,nL,qL2,R[1:]+(y,),qR2))
        else:
            e=R[-1]; nR0=(w,)+R[1:-1]
            pr=Rnfa.pushes(qR,e)
            if not pr: fails[('pushR',qR,e)]+=1
            for qR2 in pr:
                for y,qL2 in Lnfa.pops(qL):
                    succ.append((ns,L[1:]+(y,),qL2,(L[0],)+nR0,qR2))
        for s in succ:
            if s not in seen:
                seen.add(s); parent[s]=c; stack.append(s)
                if len(seen)>limit: return seen,fails,halts,parent,'LIMIT'
    return seen,fails,halts,parent,'DONE'
if __name__=='__main__':
    K=int(sys.argv[1])
    toks=sys.argv[2].split(',') if len(sys.argv)>2 else ['0','10','0010110']
    Ln=digits_left_nfa(); Rn=tok_nfa(toks)
    seen,fails,halts,parent,why=explore(K,Ln,Rn,'R','S')
    print(why,'abstract configs',len(seen),'fails',fails.most_common(8),'halts',len(halts))
    if halts:
        h=halts[0]; print('halt cfg',h)
def determinize(n, starts):
    """subset construction; returns NFA object (deterministic) whose states are frozensets; acc if any acc"""
    from collections import deque
    S0=[frozenset([s]) if not isinstance(s,frozenset) else s for s in starts]
    seen=set(S0); dq=deque(S0); edges=[]; acc=[]
    while dq:
        q=dq.popleft()
        if q & n.acc: acc.append(q)
        for x in (0,1):
            q2=frozenset(t for s in q for (y,t) in n.out[s] if y==x)
            # blank continuation: reading 0 from an accepting state may stay (blank) -> include s itself
            if x==0: q2=q2|frozenset(s for s in q if s in n.acc)
            if not q2: continue
            edges.append((q,x,q2))
            if q2 not in seen: seen.add(q2); dq.append(q2)
    d=NFA(edges,acc); d.states=seen
    d.pops=lambda q: [(x,q2) for (x,q2) in d.out[q]]
    d.pushes=lambda q,x: list(d.inn[(q,x)])
    return d
def full_dfa(n, extra_starts=()):
    starts=[frozenset([s]) for s in set(list(n.out.keys())+[t for v in n.out.values() for _,t in v])]+[frozenset(e) for e in extra_starts]
    d=determinize(n,starts)
    St=list(d.states); delta={(q,x):q2 for q in St for (x,q2) in d.out[q]}
    acc=set(d.acc)
    # inclusion: incl[(p,r)] True iff Lang(p) ⊆ Lang(r); greatest fixpoint
    incl={(p,r): True for p in St for r in St}
    changed=True
    while changed:
        changed=False
        for (p,r),v in incl.items():
            if not v: continue
            ok = (p not in acc) or (r in acc)
            if ok:
                for x in (0,1):
                    p2=delta.get((p,x))
                    if p2 is None: continue
                    r2=delta.get((r,x))
                    if r2 is None or not incl[(p2,r2)]: ok=False; break
            if not ok: incl[(p,r)]=False; changed=True
    def pushes(p,x):
        c=[q for q in St if (q,x) in delta and incl[(p,delta[(q,x)])]]
        # keep minimal languages
        m=[q for q in c if not any(incl[(q2,q)] and not incl[(q,q2)] for q2 in c)]
        if not m and TOPFALL:
            m=[q for q in St if 'TOP' in q]
        return m
    d.pushes=pushes; d.St=St; d.incl=incl
    return d
def left_nfa2():
    E=[]
    # S: stream starts at a block start: digit block 11(111)* then 0 then S, or raw (111)+ then blank
    E+= [('S',1,'d1'),('d1',1,'d2'),('d2',0,'S'),('d2',1,'d3'),('d3',1,'d4'),('d4',1,'d2')]
    E+= [('S',1,'r1'),('r1',1,'r2'),('r2',1,'R'),('R',1,'r1')]
    # Z: 0 then S
    E+= [('Z',0,'S')]
    # C_j: a block in progress of length = j mod 3 (j=1,2,0 => 'C1','C2','C0'), followed by 0 S  (pushed ones onto Z)
    E+= [('C1',1,'Z'),('C2',1,'C1'),('C0',1,'C2'),('C1',1,'C0x')]  # C1: 1 then Z, or 1 then C0
    E+= [('C0x',1,'C2x'),('C2x',1,'C1')]  # helper chain: C1 = 1 Z | 1 1 1 C1 ...
    # W_j: raw block in progress: 1^j blank with j mod 3
    E+= [('W1',1,'B'),('W1',1,'W0'),('W0',1,'W2'),('W2',1,'W1')]
    return NFA(E,['R','B','W0'] )
def right_nfa2(tokens):
    n=tok_nfa(tokens)
    E=[(q,x,q2) for q,v in n.out.items() for (x,q2) in v]
    # suffix states: ('suf',w) reads w then S
    sufs=set()
    for t in tokens:
        for i in range(1,len(t)): sufs.add(t[i:])
    for w in sufs:
        prev=('suf',w)
        for j,ch in enumerate(w):
            nxt='S' if j==len(w)-1 else ('suf',w[j+1:])
            E.append((prev,int(ch),nxt)); prev=nxt
    return NFA(E,['S'])
