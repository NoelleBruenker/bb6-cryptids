import sys, itertools
def parse(m):
    TM={}
    for s,tr in enumerate(m.split('_')):
        for b in (0,1):
            t=tr[3*b:3*b+3]
            TM[(s,b)]=None if t[2] not in 'ABCDEF' else (int(t[0]),t[1],ord(t[2])-65)
    return TM,len(m.split('_'))
def mirror(TM):
    return {k:(None if v is None else (v[0],'L' if v[1]=='R' else 'R',v[2])) for k,v in TM.items()}
def check(TM,S,D):
    # D: list of (d0,d1) per state, state 0 initial with D[0][0]==0
    n=len(D); N=n*S+1; TOP=N-1
    idx=lambda q,f: q*S+f
    T=[[0]*N for _ in range(2)]
    T[0][TOP]|=1<<TOP; T[1][TOP]|=1<<TOP
    pre=[[] for _ in range(n)]
    for q in range(n):
        for b in (0,1): pre[D[q][b]].append((q,b))
    def img(set_,b):
        out=0; x=set_
        i=0
        while x:
            if x&1: out|=T[b][i]
            x>>=1; i+=1
        return out
    changed=True
    while changed:
        changed=False
        for q in range(n):
            for f in range(S):
                row=idx(q,f)
                for r in (0,1):
                    tr=TM[(f,r)]
                    if tr is None: need=1<<TOP
                    else:
                        w,d,t=tr
                        if d=='R': need=1<<idx(D[q][w],t)
                        else:
                            need=0
                            for (q2,b) in pre[q]:
                                need|=img(img(1<<idx(q2,t),b),w)
                    if need & ~T[r][row]:
                        T[r][row]|=need; changed=True
    # start: left blank -> q0, state 0, right 0^inf: bad if can reach TOP reading zeros
    seen=1<<idx(0,0); cur=seen
    while True:
        if cur>>TOP &1: return False
        nxt=img(cur,0)|cur
        if nxt==cur: return True
        cur=nxt
def dfas(n):
    # canonical BFS-ordered complete DFAs with D[0][0]=0
    # enumerate transitions in order (0,0),(0,1),(1,0),... each target <= max_seen+1
    trans=[None]*(2*n)
    def rec(i,mx):
        if i==2*n:
            if mx==n-1: yield [(trans[2*q],trans[2*q+1]) for q in range(n)]
            return
        q=i//2
        if q>mx: return
        choices=[0] if i==0 else range(min(mx+2,n))
        for c in choices:
            trans[i]=c
            yield from rec(i+1,max(mx,c))
    yield from rec(0,0)
if __name__=='__main__':
    m=sys.argv[1]; nmax=int(sys.argv[2])
    TM,S=parse(m)
    for side,tm in (('L',TM),('R',mirror(TM))):
        for n in range(1,nmax+1):
            cnt=0
            for D in dfas(n):
                cnt+=1
                if check(tm,S,D):
                    print('FOUND',side,n,D,flush=True); sys.exit(0)
            print('none',side,n,cnt,flush=True)
