import sys, time, collections
from macro import *
from tokpat import tok
st=('P',3,[0, 2, 2, 1, 1, 1, 1, 1, 2, 0],'')
N=int(sys.argv[1]); t0=time.time(); kinds=collections.Counter(); pats=collections.defaultdict(collections.Counter)
nests=0; maxlen=0
for it in range(N):
    try: nx=step(st)
    except Gap as g: print('GAP at',it,st[0],st[1],len(st[2]),repr(st[3][:60]),g); break
    if st[0]=='C' and nx[0]=='Yg': nests+=1
    kinds[st[0]]+=1
    if st[0] in ("Yg","Xw") and it%50==0: pats[st[0]][tok(st[3][:300])]+=1
    st=nx; maxlen=max(maxlen,len(st[3]))
    if it%5000==0: print(it, time.time()-t0, st[0], st[1], len(st[2]), len(st[3]), 'nests',nests, flush=True)
print('done',it,kinds,'nests',nests,'maxT',maxlen)
for k,c in pats.items():
    print(k,len(c))
    for p,n in c.most_common(25): print('   ',n,p[:150])
