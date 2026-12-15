import itertools,collections,sys
from multiprocessing import Pool
import full
from macro import step, Gap, cfg
LN=int(sys.argv[1])
def no11(n):
    out=['']
    for _ in range(n):
        out=[s+c for s in out for c in '01' if not (c=='1' and s.endswith('1'))]
    return out
TAILS=[(3,t) for t in [[1,1,0,0],[1,1,2],[0,2,1,1],[1,0,1]]]+[(r,t) for r in (6,9,12) for t in [[],[1],[3,1],[1,1,1]]]
def job(p):
    res=collections.Counter(); ex={}
    for r0,tl in TAILS:
        st=('C',r0,list(tl),p); n0=len(p); lastC=st; mxL=len(tl); dd=0
        for it in range(400):
            cons=n0-len(st[3])
            if cons+13>n0: res['trunc']+=1; break
            try: nx=step(st)
            except Gap as g:
                try: nx=full.tm_to_C(cfg(*st),maxs=20000)
                except full.Halt: res[('HALT',st[0])]+=1; ex.setdefault(('HALT',st[0]),(tl,p,st)); break
                if nx is None: res['noC']+=1; break
                k=(st[0],str(g)[:12],len(nx[2])-len(st[2]), 'same' if nx[2]==st[2] else ('prefix' if nx[2][:len(st[2])]==st[2] else 'MOD')); res[k]+=1; ex.setdefault(k,(st[2][-4:],st[3][:14],nx[2][-5:]))
            except full.Halt: res['HALTm']+=1; break
            except Exception as e: res['EXC '+type(e).__name__]+=1; ex.setdefault('EXC',(tl,p,st)); break
            if nx[0]=='C' and it>0:
                res['C']+=1; L=len(nx[2])
                if nx[1]!=st[1] or (nx[1]==3 and all(d==0 for d in nx[2]) and st[0]=='Yg'): mxL=L
                mxL=max(mxL,L)
                if L-mxL<=-2: kk=('DD',L-mxL,p.startswith('0010110'),p.count('11')); res[kk]+=1; ex.setdefault(kk,(tl,r0,p,nx))
            st=nx
    return res,ex
if __name__=='__main__':
    tails=no11(LN)
    X='0010110'; fr=set()
    for t in tails:
        base=['0010110'+t] if not t.startswith('1') else ['00'+t]
        for b in base:
            for i in range(2,len(b)-4):
                if b[i-1]=='0' and b[i]=='0': fr.add(b[:i]+X+b[i:])
    fronts=sorted(fr)
    print('fronts',len(fronts),flush=True)
    R=collections.Counter(); E={}
    with Pool(4) as p:
        for r,e in p.imap_unordered(job,fronts,chunksize=256):
            R.update(r)
            for k,v in e.items(): E.setdefault(k,v)
    for k,v in sorted(R.items(),key=str): print(k,v,E.get(k))
