import collections,sys,pickle
from multiprocessing import Pool
import full
from macro import step, Gap, cfg
K=7
TAILS=[(3,[1,1,0,0]),(3,[1,1,2]),(3,[0,2,1,1]),(3,[1,0,1]),(6,[1,1]),(9,[3,1]),(12,[1,1,1]),(6,[]),(12,[]),(3,[0]),(3,[0,1]),(3,[0,0,0]),(3,[1,1,1,0,1,1])]
FF=PP=None
def init(f,p):
    global FF,PP; FF=f; PP=p
def gen(n,FF,PP):
    out=[]
    def rec(s):
        if len(s)==n: out.append(s); return
        for c in '01':
            t=s+c
            if len(t)>=K and t[-K:] not in FF: continue
            if len(t)==K and t not in PP: continue
            rec(t)
    rec(''); return out
def facts(T):
    t=T.rstrip('0')+'0'*K
    return t[:K], {t[i:i+K] for i in range(len(t)-K+1)}
def job(T):
    newF=set(); newP=set(); res=collections.Counter(); ex={}
    for r,ds in TAILS:
        st=('C',r,list(ds),T); n0=len(T)
        for it in range(60):
            if n0-len(st[3])+14>n0: res['trunc']+=1; break
            try: nx=step(st)
            except Gap:
                try: nx=full.tm_to_C(cfg(*st),maxs=20000)
                except full.Halt: res['HALT']+=1; ex.setdefault('HALT',(r,ds,T,st)); break
                if nx is None: res['noC']+=1; break
            except full.Halt: res['HALTm']+=1; break
            except Exception as e: res['EXC']+=1; ex.setdefault('EXC',(r,ds,T,repr(e)[:50])); break
            if nx[0]=='C':
                p,F=facts(nx[3])
                if p not in PP: newP.add(p)
                newF|={f for f in F if f not in FF}
                res['C']+=1; break
            st=nx
    return newF,newP,res,ex
if __name__=='__main__':
    n=int(sys.argv[1]); FF,PP=pickle.load(open('lk7.pkl','rb'))
    for rnd in range(6):
        fr=[s+'0'*0 for s in gen(n,FF,PP)]
        fr=[s+'0010' for s in fr]
        NF=set(); NP=set(); R=collections.Counter(); E={}
        with Pool(4,initializer=init,initargs=(FF,PP)) as p:
            for a,b,r,e in p.imap_unordered(job,fr,chunksize=200):
                NF|=a; NP|=b; R.update(r)
                for k,v in e.items(): E.setdefault(k,v)
        print('round',rnd,'fronts',len(fr),dict(R),'newF',sorted(NF),'newP',sorted(NP),flush=True)
        for k,v in E.items(): print('  ',k,v)
        if not NF and not NP: print('CLOSED'); break
        FF|=NF; PP|=NP
    pickle.dump((FF,PP),open('lk7c.pkl','wb'))
