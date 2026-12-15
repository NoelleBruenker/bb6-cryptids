import collections,sys,itertools,pickle
from multiprocessing import Pool
import full
from macro import step, Gap, cfg
W=lambda n:'00'+'10'*n
X='0010110'
K=int(sys.argv[1]) if len(sys.argv)>1 else 4
CAP=16
def runs(T):
    T=T.rstrip('0')+'0'; out=[]; i=0
    while i<len(T):
        if T.startswith('10',i):
            k=0
            while T.startswith('10',i): i+=2; k+=1
            out.append(('A',k))
        elif T[i]=='0':
            k=0
            while i<len(T) and T[i]=='0': i+=1; k+=1
            out.append(('Z',k))
        else:
            k=0
            while i<len(T) and T[i]=='1' and not T.startswith('10',i): i+=1; k+=1
            out.append(('O',k))
    return out
def unruns(rs): return ''.join('10'*k if t=='A' else ('0'*k if t=='Z' else '1'*k) for t,k in rs)
def front_of(T):
    rs=runs(T)
    # front = runs up to K, but stop the front where an interior word boundary starts: we keep first K runs
    return tuple(rs[:K])
TAILS=[(3,[1,1,0,0]),(3,[1,1,2]),(3,[0,2,1,1]),(3,[1,0,1]),(3,[0,1]),(6,[0,1]),(12,[0,1,1]),(9,[3,1]),(6,[1,1]),(12,[1,1,1]),(6,[]),(3,[0]),(3,[0,0,0]),(3,[2,0,0,1,1])]
CONT=[ ''.join(W(n) for n in ws)+W(1) for k in (0,1,2) for ws in itertools.product(range(1,14),repeat=k)]
def job(f):
    res=collections.Counter(); newf=set(); ex={}
    fs=unruns(f)
    # front must end at a run boundary consistent with continuing words: if last run is A, next must be Z(2) start
    for cont in CONT:
        T=fs+cont
        for r0,tl in TAILS:
            st=('C',r0,list(tl),T); n0=len(T)
            for it in range(200):
                if n0-len(st[3])+14>n0: res['trunc']+=1; break
                if st[0]=='C' and st[3].startswith(X) and all(d%2 for d in st[2]) and st[1]%6==0: res['XNEST']+=1; break
                try: nx=step(st); how='rule'
                except Gap:
                    try: nx=full.tm_to_C(cfg(*st),maxs=20000); how='gap'
                    except full.Halt: res['HALT']+=1; ex.setdefault('HALT',(r0,tl,T,st)); break
                    if nx is None: res['noC']+=1; break
                    if nx[2][:len(st[2])]!=st[2]: res['gapMOD']+=1; ex.setdefault('gapMOD',(st[0],st[2][-4:],st[3][:16],nx[2][-5:],f))
                except full.Halt: res['HALTm']+=1; break
                except Exception as e: res['EXC']+=1; ex.setdefault('EXC',(T,repr(e)[:50])); break
                if nx[0]=='C' and it>0:
                    T2=nx[3].rstrip('0')+'0'; b=T2[7:] if T2.startswith(X) else T2
                    if '11' in b: res['notS1']+=1; ex.setdefault('notS1',(st[0],st[3][:16],'->',nx[3][:16],f))
                    fr=front_of(nx[3])
                    if all(k<=CAP for t,k in fr): newf.add(fr)
                    else: res['capped']+=1
                    res['C']+=1; break
                st=nx
    return f,newf,res,ex
if __name__=='__main__':
    seeds=set()
    for j in range(5): seeds.add(front_of(X+'10'*j+W(2)+W(1)))
    for n in range(1,14): seeds.add(front_of(W(n)+W(2)+W(1)))
    import os
    if os.path.exists('extra_seeds_fixed.pkl'): seeds|=pickle.load(open('extra_seeds_fixed.pkl','rb'))
    seen=set(); todo=set(seeds); R=collections.Counter(); E={}; rnd=0
    while todo and rnd<12:
        rnd+=1; batch=sorted(todo); seen|=todo; todo=set()
        with Pool(4) as p:
            for f,nf,r,e in p.imap_unordered(job,batch,chunksize=4):
                R.update(r)
                for k,v in e.items(): E.setdefault(k,v)
                todo|= (nf-seen)
        print('round',rnd,'fronts',len(seen),'new',len(todo),dict(R),flush=True)
    for k,v in E.items(): print(k,v)
    pickle.dump(seen,open('fronts2.pkl','wb'))
    print(sorted(seen)[:40])
