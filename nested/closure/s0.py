import re,itertools,collections,sys
from multiprocessing import Pool
import full
from macro import step, Gap, cfg
X='0010110'
SUF=[X[i:] for i in range(1,7)]
S0=re.compile(r'^(?:'+'|'.join(SUF)+r')?(?:0|10|0010110)*$')
def inS0(T): return bool(S0.match(T.rstrip('0')+'0')) or T.strip('0')==''
def gen(n):
    # all S0 strings of length exactly n (DFS over tokens)
    out=set()
    def rec(s):
        if len(s)>=n: out.add(s[:n]); return
        for t in ('0','10',X): rec(s+t)
    for p in ['']+SUF: rec(p)
    return [s for s in out if inS0(s) or True]
TAILS=[(3,[1,1,0,0]),(3,[1,1,2]),(3,[0,2,1,1]),(3,[1,0,1]),(3,[1,1,1,0,1,1]),(6,[1,1]),(9,[3,1]),(12,[1,1,1]),(6,[]),(12,[]),(3,[0]),(3,[0,1])]
KINDS=['C','PC','Aw','Dp','Yg','Xw','P','Q']
def job(T):
    res=collections.Counter(); ex={}
    for kind in KINDS:
        if kind in ('P','Q'): Ts=['']
        else: Ts=[T]
        for TT in Ts:
            for r,ds in TAILS:
                st=(kind,r,list(ds),TT)
                try: nx=step(st); how='rule'
                except Gap:
                    try: nx=full.tm_to_C(cfg(*st),maxs=20000); how='gap'
                    except full.Halt: res[(kind,'HALT')]+=1; ex.setdefault((kind,'HALT'),(ds,TT)); continue
                    if nx is None: res[(kind,'noC')]+=1; continue
                except Exception as e: res[(kind,'EXC')]+=1; continue
                ok=inS0(nx[3])
                # junction check: only meaningful if consumption stayed inside our window
                res[(kind,how,'in' if ok else 'OUT')]+=1
                if not ok: ex.setdefault((kind,how,'OUT'),(ds,TT[:20],nx[0],nx[3][:24]))
    return res,ex
if __name__=='__main__':
    n=int(sys.argv[1]); Ts=gen(n)
    # pad: window + a long continuation in S0 so suffix stays legal
    Ts=[t+'0010'+'0'*4 for t in Ts]
    print('fronts',len(Ts),flush=True)
    R=collections.Counter(); E={}
    with Pool(4) as p:
        for r,e in p.imap_unordered(job,Ts,chunksize=200):
            R.update(r)
            for k,v in e.items(): E.setdefault(k,v)
    for k,v in sorted(R.items(),key=str): print(k,v,E.get(k,''))
