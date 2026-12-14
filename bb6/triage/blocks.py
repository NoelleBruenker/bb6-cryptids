# blocks.py TM STEPS SIDE : run-length tape at each record break on SIDE (L/R), plus step deltas
import sys,itertools
sys.setrecursionlimit(10000)
def parse(s):
    T={}
    for i,blk in enumerate(s.split('_')):
        for r in range(2):
            c=blk[3*r:3*r+3]
            T[(i,r)]=None if c[2] in '-HZ' else (int(c[0]),1 if c[1]=='R' else -1,ord(c[2])-65)
    return T
tm=sys.argv[1]; N=int(float(sys.argv[2])); side=sys.argv[3]; K=int(sys.argv[4]) if len(sys.argv)>4 else 40
T=parse(tm); 
from array import array
SZ=1<<22; tape=bytearray(SZ); pos=SZ//2; st=0; lo=hi=pos; last=0; out=[]
for t in range(N):
    r=tape[pos]; tr=T[(st,r)]
    if tr is None: print('HALT',t); break
    w,m,n=tr; tape[pos]=w; pos+=m; st=n
    if pos<lo: 
        lo=pos
        if side=='L': out.append((t,t-last,'ABCDEF'[st],bytes(tape[lo:hi+1]))); last=t
    if pos>hi:
        hi=pos
        if side=='R': out.append((t,t-last,'ABCDEF'[st],bytes(tape[lo:hi+1]))); last=t
    if len(out)>K: out.pop(0)
for t,dt,s,b in out:
    rl=' '.join(f'{k}{len(list(g))}' for k,g in itertools.groupby(b.decode('latin1').replace('\x00','0').replace('\x01','1')))
    print(t,dt,s,(rl[:300] if len(sys.argv)<6 else rl[-int(sys.argv[5]):]))
