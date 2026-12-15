import sys,collections,re
sys.argv=['x','12','4','10','1','14']
import a2tree5 as a
from full import fstep, Halt
C=collections.Counter(); ex={}
orig=a.verdict
def verdict(j,h,ws):
    pre,xend=a.build(h,ws); T=pre+a.FILL; st=('C',3,[0]*(2*j+1),T); n0=len(T); lim=len(pre); prev=0
    for it in range(3000):
        cons=n0-len(st[3])
        if prev+14>lim: return 'need',0
        if cons+14>lim and not (it>0 and len(st[2])>=4 and cons>xend+2): return 'need',0
        prev=cons
        if it>0 and cons>xend+2 and len(st[2])>=4:
            t=st[3]
            m=re.match(r'((?:00(?:10)+)*)',t); restw=t[m.end():].rstrip('0')
            k=(st[0], t[:3], 'wordstruct' if restw=='' or re.fullmatch(r'(?:00(?:10)+)*0*',t[m.end():]) else 'other:'+t[:10])
            C[k]+=1; ex.setdefault(k,(j,h,ws,t[:30]))
            return 'ok',0
        try: st=fstep(st)
        except Halt: return 'HALT',0
    return 'long',0
a.verdict=verdict
for j in (0,1,2):
    for h in range(10): a.solve((j,h))
for k,v in sorted(C.items(),key=str): print(k,v,ex[k])
