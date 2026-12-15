import collections,sys
from multiprocessing import Pool
import full
from macro import step, Gap, cfg
from gaps1 import no11
X='0010110'
def s1(T):
    T=T.rstrip('0')+'0'; b=T[7:] if T.startswith(X) else T
    return '11' not in b
TAILS=[(3,[1,1,0,0]),(3,[1,1,2]),(3,[0,2,1,1]),(3,[1,0,1]),(3,[0,1]),(6,[0,1]),(12,[0,1,1]),(6,[0,1,1]),(12,[0,1]),(9,[3,1]),(6,[1,1]),(12,[1,1,1]),(6,[]),(3,[0]),(3,[0,0,0]),(18,[1,1,1,1,1,1])]
def job(p):
    res=collections.Counter(); ex={}
    for r0,tl in TAILS:
        st=('C',r0,list(tl),p); n0=len(p)
        for it in range(400):
            if n0-len(st[3])+14>n0: res['trunc']+=1; break
            nestX = st[0]=='C' and st[3].startswith(X) and all(d%2 for d in st[2]) and st[1]%6==0
            if nestX: res['Xfront_nest(window)']+=1; break
            try: nx=step(st); how='rule'
            except Gap:
                try: nx=full.tm_to_C(cfg(*st),maxs=20000); how='gap'
                except full.Halt: res['HALT']+=1; ex.setdefault('HALT',(r0,tl,p,st)); break
                if nx is None: res['noC']+=1; break
                if nx[2][:len(st[2])]!=st[2]: res['gapMOD']+=1; ex.setdefault('gapMOD',(st[0],st[2][-4:],st[3][:16],nx[2][-5:]))
            except full.Halt: res['HALTm']+=1; break
            except Exception as e: res['EXC']+=1; ex.setdefault('EXC',(r0,tl,p,repr(e)[:60])); break
            if nx[0] in ('C','PC') and not s1(nx[3]): res[('notS1',how,st[0])]+=1; ex.setdefault(('notS1',how,st[0]),(st[0],st[1],st[2][-4:],st[3][:16],'->',nx[0],nx[3][:16])); break
            st=nx
    return res,ex
if __name__=='__main__':
    LN=int(sys.argv[1]); tails=no11(LN)
    fronts=[X+t+'0010' for t in tails if not t.startswith('1')]+['00'+t+'0010' for t in tails if t.startswith('1')]
    print('fronts',len(fronts),flush=True)
    R=collections.Counter(); E={}
    with Pool(4) as p:
        for r,e in p.imap_unordered(job,fronts,chunksize=256):
            R.update(r)
            for k,v in e.items(): E.setdefault(k,v)
    for k,v in sorted(R.items(),key=str): print(k,v,E.get(k,''))
