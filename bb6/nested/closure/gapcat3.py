# Catalogue every gap left under macro2 (closure, 3 words sizes<=8, and window trees): kind + token abstraction of T's first 2 tokens.
import collections,re,itertools,sys
import macro, macro2, macro3, full
macro.step=macro3.step; full.step=macro3.step
from macro import Gap,cfg
import frontclose as fc; fc.K=4
import pickle
def tokabs(T):
    out=[]; i=0
    for _ in range(3):
        m=re.match(r'0010110((?:10)*)|00((?:10)+)|0((?:10)*)|1',T[i:])
        if not m or m.end()==0: out.append('end' if not T[i:].strip('0') else '?'); break
        g=m.group(0)
        if g.startswith('0010110'): out.append('X%d'%(len(m.group(1))//2))
        elif m.group(2) is not None: n=len(m.group(2))//2; out.append('W%d'%n if n<3 else 'W(%d)'%(n%3))
        elif g=='1': out.append('1')
        else: h=len(m.group(3))//2; out.append('H%d'%h if h<3 else 'H(%d)'%(h%3))
        i+=m.end()
        if not T[i:].strip('0'): out.append('end'); break
    return tuple(out)
C=collections.Counter(); EX={}
seen=pickle.load(open('extra_seeds_fixed.pkl','rb'))
X=fc.X
CONTS=[''.join(fc.W(n) for n in ws)+fc.W(1) for k in range(3) for ws in itertools.product(range(1,10),repeat=k)]
for f in sorted(seen):
    fs=fc.unruns(f)
    for cont in CONTS:
        for r0,tl in fc.TAILS[:6]:
            st=('C',r0,list(tl),fs+cont)
            for it in range(300):
                if st[0]=='C' and st[3].startswith(X) and all(d%2 for d in st[2]) and st[1]%6==0: break
                try: nx=macro3.step(st)
                except Gap:
                    key=(st[0],tokabs(st[3])); C[key]+=1
                    nx=full.tm_to_C(cfg(*st))
                    EX.setdefault(key,(st[3][:30],nx[0],nx[2][len(st[2]):],nx[3][:24]))
                if nx[0]=='C' and it>0: break
                st=nx
for k,v in sorted(C.items(),key=str): print(k,v,EX[k])
