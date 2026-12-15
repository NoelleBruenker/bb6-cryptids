# macro4: macro3 rules + the 14 Lean-proved local window steps (WinLocal.lean). No raw-TM simulation anywhere:
# if neither applies, raise Gap. A local step rewrites literal cells around the head of the macro config and the result
# is re-read as a macro state (tmmacro.classify).
import pickle
import macro3, tmmacro
from macro import Gap, cfg
RULES=pickle.load(open('/home/claude/w/clos/winlocal_rules.pkl','rb'))
LOC=[]
for name,doc,a,b,n in RULES:
    pa=a.split(); pb=b.split()
    ia=next(i for i,p in enumerate(pa) if p.endswith('>')); ib=next(i for i,p in enumerate(pb) if p.endswith('>'))
    LOC.append((name, ''.join(pa[1:ia]), pa[ia][0], ''.join(pa[ia+1:-1]), ''.join(pb[1:ib]), pb[ib][0], ''.join(pb[ib+1:-1])))
STAT={}
def local(st):
    L,s,R=cfg(*st); R=R+'0'*16
    for name,l,sa,r,l2,sb,r2 in LOC:
        if sa==s and L.endswith(l) and R.startswith(r):
            L2=L[:len(L)-len(l)]+l2; R2=r2+R[len(r):]
            tape=list(L2+R2); pos=len(L2)
            c=tmmacro.classify(tape,pos,sb) or tmmacro.classify_yg(tape,pos,sb)
            if c is None: continue
            STAT[name]=STAT.get(name,0)+1
            return c
    return None
def step(st):
    try: return macro3.step(st)
    except Gap:
        c=local(st)
        if c is None: raise Gap('macro4: no rule for %s %s'%(st[0],st[3][:20]))
        return c
