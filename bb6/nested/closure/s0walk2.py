import re,collections,sys
from multiprocessing import Pool
import full
from macro import step, Gap, cfg
from s0b import inS0
X='0010110'
def toks_strings(n):
    out=set()
    def rec(s):
        if len(s)>=n: out.add(s[:n]); return
        for t in ('0','10',X): rec(s+t)
    rec(''); return sorted(out)
TAILS=[(3,[1,1,0,0]),(3,[1,1,2]),(3,[0,2,1,1]),(3,[1,0,1]),(6,[1,1]),(9,[3,1]),(12,[1,1,1]),(6,[]),(3,[0]),(3,[0,1]),(3,[0,0,0])]
def job(T):
    res=collections.Counter(); ex={}
    for r,ds in TAILS:
        st=('C',r,list(ds),T); n0=len(T)
        for it in range(400):
            if n0-len(st[3])+14>n0: res['trunc']+=1; break
            try: nx=step(st); how='rule'
            except Gap:
                try: nx=full.tm_to_C(cfg(*st),maxs=20000); how='gap'
                except full.Halt: res['HALT']+=1; ex.setdefault('HALT',(r,ds,T,st)); break
                if nx is None: res['noC']+=1; break
            except full.Halt: res['HALTm']+=1; break
            except Exception as e: res['EXC']+=1; ex.setdefault('EXC',(r,ds,T,st,repr(e)[:60])); break
            if not inS0(nx[3]):
                k=('OUT',st[0],how); res[k]+=1; ex.setdefault(k,(st[0],st[2][-4:],st[3][:20],'->',nx[0],nx[3][:20])); break
            st=nx
    return res,ex
if __name__=='__main__':
    n=int(sys.argv[1]); fr=[]
    for s in toks_strings(n):
        for p in ('0010110','0010','001010'):
            T=p+s+'0010'
            if inS0(T): fr.append(T)
    print('fronts',len(fr),flush=True)
    R=collections.Counter(); E={}
    with Pool(4) as p:
        for r,e in p.imap_unordered(job,fr,chunksize=100):
            R.update(r)
            for k,v in e.items(): E.setdefault(k,v)
    for k,v in sorted(R.items(),key=str): print(k,v,E.get(k,''))
