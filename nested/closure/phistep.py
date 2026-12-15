import sys,collections
sys.path.insert(0,'/home/claude/w/clos')
import macro4
def dc(ds):
    i=len(ds)
    while i>0 and ds[i-1]==1: i-=1
    return 1 if i>=1 and ds[i-1]==0 else 0
def phi(ds): return len(ds)-dc(ds)
s=('Yg',3,[0]*5,'0100010100010100010100010100010100010')
C=collections.Counter(); ex={}
for i in range(int(sys.argv[1])):
    s0=s; s=macro4.step(s)
    d=phi(s[2])-phi(s0[2])
    nest = s0[0]=='C' and s[0]=='Yg'
    key=(s0[0],s[0],max(-2,min(d,2)),'nest' if nest else '')
    C[key]+=1
    if d<0 and not nest: ex.setdefault(key,(s0[2][-5:],s0[3][:12],s[2][-6:]))
for k,v in sorted(C.items()): print(k,v)
for k,v in ex.items(): print(k,v)
