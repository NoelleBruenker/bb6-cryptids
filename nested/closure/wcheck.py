import sys,itertools,collections,random
from multiprocessing import Pool
from full import fstep, Halt
import full
from s2 import tok
def phi_odd(ds):
    for x in reversed(ds):
        if x!=1: return x==0
    return False
def front(T):
    if T.startswith('0010110'): return 'X'
    t=tok(T.rstrip('0')+'0') if T.strip('0') else ['E']
    return t[0]
def run(args):
    st,N=args
    stats=collections.Counter(); ex={}
    prod=None; prevkind=None; lastC=None
    try:
        for it in range(N):
            k=st[0]
            if k=='C':
                f=front(st[3])
                if f=='X':
                    stats['Xfront']+=1
                    if not phi_odd(st[2]): stats['W_BAD']+=1; ex.setdefault('W_BAD',(it,st[1],st[2][-8:],st[3][:30],prevkind))
                lastC=(prevkind,f)
            st2=fstep(st)
            if k in('PC','Aw') and st2[0]=='Yg':
                S=st[2]+[1] if k=='Aw' else st[2]
                if st2[2]==S:
                    key=('bare',k,lastC,phi_odd(S)); stats[key]+=1; ex.setdefault(key,(it,st[1],st[2][-8:],st[3][:30]))
            prevkind=k; st=st2
    except Halt as h: stats['HALT']+=1; ex['HALT']=str(h)
    except Exception as e: stats['EXC:'+type(e).__name__]+=1
    return stats,ex
if __name__=='__main__':
    jobs=[]
    for j in range(0,3):
      for n in range(1,4):
        for ks in itertools.product(range(3),repeat=n):
          for fold,parent in [(1,''),(4,'0010'),(7,'0010'),(1,'0010'),(4,'0010100010'),(1,'0010100010'),(4,'00101010100010'),(1,'00101010101010100010'),(4,'00101010101010100010'),(10,'0010')]:
            jobs.append((('C',6*j+6,[2*k+1 for k in ks],'00'+'10'*fold+parent),4000))
    for (r,n,tail) in [(18,11,'0010101010'+'0010'),(18,12,'0010'),(24,11,'0010101010'+'0010')]:
        jobs.append((('C',r,[1]*n,tail),20000))
    for a in range(1,9):
        for d in (3,5,7):
            for b in (30,70,100):
                jobs.append((('P',12,[1]*a+[d]+[1]*b,''),3000))
    print(len(jobs),flush=True)
    tot=collections.Counter(); exs={}
    with Pool(4) as p:
        for s,e in p.imap_unordered(run,jobs,chunksize=8):
            tot.update(s)
            for k,v in e.items(): exs.setdefault(k,v)
    for k,v in sorted(tot.items(),key=str): print(k,v,exs.get(k,''))
