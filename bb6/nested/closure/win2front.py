import sys,collections,pickle
sys.argv=['x','12','4','10','1','14']
import a2tree5 as a
from full import fstep, Halt
import frontclose; frontclose.K=4
from frontclose import front_of
FR=pickle.load(open('fronts2.pkl','rb'))
C=collections.Counter(); ex={}
def verdict(j,h,ws):
    pre,xend=a.build(h,ws); T=pre+a.FILL*3; st=('C',3,[0]*(2*j+1),T); n0=len(T); lim=len(pre); prev=0
    acc=False
    for it in range(5000):
        cons=n0-len(st[3])
        if not acc:
            if prev+14>lim: return 'need',0
            if cons+14>lim and not (it>0 and len(st[2])>=4 and cons>xend+2): return 'need',0
            prev=cons
            if it>0 and cons>xend+2 and len(st[2])>=4: acc=True; accit=it; continue
        else:
            if st[0]=='C':
                f=front_of(st[3]); inpre = cons < lim
                k=('in' if f in FR else ('big' if any(x>16 for t,x in f) else 'NEW'), 'withinprefix' if inpre else 'pastprefix')
                C[k]+=1
                if k[0]=='NEW': ex.setdefault(f,(j,h,ws))
                return 'ok',0
        try: st=fstep(st)
        except Halt: C['HALT']+=1; return 'HALT',0
    C['long']+=1; return 'long',0
a.verdict=verdict
for j in (0,1,2):
    for h in range(10): a.solve((j,h))
print(C)
for k,v in list(ex.items())[:15]: print(k,v)
print('distinct NEW fronts',len(ex))
if ex: pickle.dump(set(ex.keys()),open('extra_seeds_new.pkl','wb'))
