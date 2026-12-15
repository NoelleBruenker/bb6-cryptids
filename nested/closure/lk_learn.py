import collections,sys,pickle
from multiprocessing import Pool
import full
from macro import step, Gap, cfg
import s0walk as w
K=int(sys.argv[2])
def job(T):
    F=set(); P=set()
    for r,ds in w.TAILS:
        st=('C',r,list(ds),T); n0=len(T)
        for it in range(400):
            if n0-len(st[3])+14>n0: break
            try: nx=step(st)
            except Gap:
                try: nx=full.tm_to_C(cfg(*st),maxs=20000)
                except Exception: break
                if nx is None: break
            except Exception: break
            if nx[0]=='C':
                t=nx[3].rstrip('0')+'0'*K
                P.add(t[:K])
                for i in range(len(t)-K+1): F.add(t[i:i+K])
            st=nx
    return F,P
if __name__=='__main__':
    n=int(sys.argv[1]); fr=[]
    for s in w.toks_strings(n):
        for p in ('0010110','0010','001010'):
            T=p+s+'0010'
            if w.inS0(T): fr.append(T)
    FF=set(); PP=set()
    with Pool(4) as p:
        for F,P in p.imap_unordered(job,fr,chunksize=100): FF|=F; PP|=P
    print('K',K,'factors',len(FF),'of',2**K,'prefixes',len(PP))
    pickle.dump((FF,PP),open('lk%d.pkl'%K,'wb'))
    print(sorted(f for f in FF if '11' in f)[:60])
    print('prefixes',sorted(PP))
