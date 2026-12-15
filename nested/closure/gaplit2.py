# Window trees with gaps resolved only up to the first macro state (tmmacro). Records the literal window each gap visits.
import sys,collections,pickle
sys.argv=['x','12','4','10','1','14']
import macro, macro3, full
macro.step=macro3.step; full.step=macro3.step
from macro import Gap,cfg
import tmmacro, period, cert
LIT=collections.Counter(); EXT=collections.Counter(); V=collections.Counter(); KIN=collections.Counter()
def fstep2(st):
    try: return macro3.step(st)
    except Gap:
        res=tmmacro.tm_to_macro(st)
        if res is None: raise RuntimeError('no macro state')
        nx,lo,hi,n=res
        L,s,R=cfg(*st); o=L+R+'0'*200; p0=len(L)
        LIT[(s,o[p0+lo:p0],o[p0:p0+hi+1],n)]+=1; EXT[(-lo,hi)]+=1; KIN[(st[0],nx[0])]+=1
        return nx
cert.fstep=fstep2
for j in (0,1,2):
    for h in range(6):
        for ws,v in period.leaves(j,h):
            r=cert.traj(j,h,ws); V[(r[0]==v)]+=1
print('verdicts unchanged',dict(V))
print('distinct literal windows',len(LIT),'occurrences',sum(LIT.values()))
print('max left',max(a for a,b in EXT),'max right',max(b for a,b in EXT))
print(KIN)
pickle.dump(LIT,open('gaplit2.pkl','wb'))
for k,v in LIT.most_common(): print(k,v)
