# snap.py TM T0 T1 K : print run-length tape + head every (T1-T0)/K steps
import sys,itertools
def parse(s):
    T={}
    for i,blk in enumerate(s.split('_')):
        for r in range(2):
            c=blk[3*r:3*r+3]
            T[(i,r)]=None if c[2] in '-HZ' else (int(c[0]),1 if c[1]=='R' else -1,ord(c[2])-65)
    return T
tm=sys.argv[1]; T0=int(float(sys.argv[2])); T1=int(float(sys.argv[3])); K=int(sys.argv[4])
T=parse(tm); SZ=1<<22; tape=bytearray(SZ); pos=SZ//2; st=0; lo=hi=pos
step=(T1-T0)//K; nxt=T0
for t in range(T1+1):
    if t==nxt:
        s=''.join('01'[x] for x in tape[lo:hi+1]); hp=pos-lo
        s=s[:hp]+'|'+'ABCDEF'[st]+'|'+s[hp:]
        rl=' '.join(f'{k}{len(list(g))}' if k in '01' else k for k,g in itertools.groupby(s))
        print(t,rl[:400]); nxt+=step
    r=tape[pos]; tr=T[(st,r)]
    if tr is None: print('HALT',t); break
    w,m,n=tr; tape[pos]=w; pos+=m; st=n; lo=min(lo,pos); hi=max(hi,pos)
