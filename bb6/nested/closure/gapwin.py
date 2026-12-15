# count gaps left under macro3 in all window trees (a2tree5/6 leaves trajectories)
import sys,collections
sys.argv=['x','12','4','10','1','14']
import macro, macro3, full
macro.step=macro3.step; full.step=macro3.step
from macro import Gap
import period, cert
C=collections.Counter(); EX={}
orig=full.tm_to_C
import tokabs as _g
def spy(c,maxs=5_000_000):
    C['gap']+=1; return orig(c,maxs)
_fstep=full.fstep
def fstep2(st):
    try: return macro3.step(st)
    except Gap:
        k=(st[0],_g.tokabs(st[3]) if st[3] else ('empty',))
        C[k]+=1
        if k not in EX:
            nx=orig(macro.cfg(*st)); EX[k]=(st[1],st[2][-3:],st[3][:30],'->',nx and (nx[0],nx[2][len(st[2])-3:],nx[3][:24]))
        return _fstep(st)
cert.fstep=fstep2
full.tm_to_C=spy
n=0
for j in (0,1,2):
    for h in range(6):
        for ws,v in period.leaves(j,h):
            cert.traj(j,h,ws); n+=1
print('leaves',n,'gaps',C['gap'])
for k,v in C.most_common(40): print(k,v,EX.get(k))
