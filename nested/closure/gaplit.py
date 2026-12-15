# For every raw-TM fallback inside the window trees (macro3), record the literal window of cells the gap visits:
# (start state, cells left of the head it visits, cells right) and how many distinct literal windows there are.
import sys,collections,pickle
sys.argv=['x','12','4','10','1','14']
import macro, macro3, full
macro.step=macro3.step; full.step=macro3.step
from macro import Gap,cfg
from fz import TR
import period, cert
LIT=collections.Counter(); EXT=collections.Counter(); EX={}
def lit(st):
    L,s,R=cfg(*st); tape=list(L+R+'0'*60); pos=len(L); p0=pos; lo=hi=pos; state=s
    import re
    for n in range(1,100000):
        b=int(tape[pos]); tr=TR[state,b]
        w,d,ns=tr; tape[pos]=str(w); pos+=d; state=ns; lo=min(lo,pos); hi=max(hi,pos)
        if state=='D' and tape[pos]=='0':
            left=''.join(tape[:pos]).lstrip('0')
            m=re.fullmatch(r'(1+?)('+full.DG+r'*)',left)
            if m and len(m.group(1))%3==0: break
    orig=L+R+'0'*60
    return (s, orig[lo:p0], orig[p0:hi+1]), (p0-lo, hi-p0, n)
_f=full.fstep
def fstep2(st):
    try: return macro3.step(st)
    except Gap:
        k,e=lit(st); LIT[k]+=1; EXT[(e[0]>=12, e[1]>=40)]+=1
        if e[0]>=12 or e[1]>=40: EX.setdefault((e[0]>=12, e[1]>=40),(st[0],st[2][-4:],st[3][:40],e))
        return _f(st)
cert.fstep=fstep2
for j in (0,1,2):
    for h in range(6):
        for ws,v in period.leaves(j,h): cert.traj(j,h,ws)
print('distinct literal windows',len(LIT),'occurrences',sum(LIT.values()))
print(EXT); print(EX)
pickle.dump(LIT,open('gaplit.pkl','wb'))
