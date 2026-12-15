# collect real flip states (C state just before flip, with its tape), then mutate the tape after m tokens
import sys,collections,pickle,random,re
sys.path.insert(0,'/mnt/project-files/bb6/nested/closure')
from hx4lib import *
import full
from ex4 import ftoks
def collect(seed):
    jb,meta=mk(seed); st,N=jb; out=[]
    try:
        for it in range(N):
            nx=full.fstep(st)
            if st[0]=='C' and st[1]%6==3 and nx[1]%6==0 and st[3].rstrip('0') not in ('001',): out.append(st)
            st=nx
    except Exception: pass
    return out
MS=[1]
Wt=lambda n:'00'+'10'*n; Xt=lambda j:'0010110'+'10'*j; Ht=lambda p:'0'+'10'*p
tok=re.compile(r'0010110(?:10)*|00(?:10)+|0(?:10)+')
def cut(T,m):
    i=0
    for _ in range(m):
        mm=tok.match(T,i)
        if not mm: return None
        i=mm.end()
    return T[:i]
def randtail(rng):
    tk=[];prev2=True;s=''
    for _ in range(rng.randint(0,8)):
        c=rng.random()
        if c<0.15 and prev2: s+=Xt(rng.randint(0,6)); prev2=False; continue
        n=rng.choice([1,2,2,2,3,4,5,7,8,10]); s+=Wt(n); prev2=(n%3==2)
    return s+Wt(1)
def job(a):
    st,seed=a; rng=random.Random(seed); out=collections.Counter(); ex=[]
    for trial in range(40):
        m=MS[trial%len(MS)]; pre=cut(st[3],m)
        if pre is None: continue
        s=(st[0],st[1],st[2],pre+randtail(rng)); inph=False
        try:
            for it in range(3000):
                nx=full.fstep(s)
                if s[0]=='C':
                    if s[1]%6==3 and nx[1]%6==0: inph=True
                    if inph and s[3].startswith('0010110') and s[2] and all(d%2 for d in s[2]) and s[1]%6==0:
                        out['XNEST_m%d'%m]+=1; ex.append((st[2][-6:],st[3][:40],m,s[3][:30])); break
                    if inph and (nx[0]=='Yg'): out['nest_ok']+=1; break
                    if inph and nx[1]%6==3: out['flipback']+=1; break
                s=nx
            else: out['timeout']+=1
        except full.Halt: out['HALT']+=1; ex.append(('HALT',st[2][-6:],st[3][:40],m))
        except Exception: out['EXC']+=1
    return out,ex
if __name__=='__main__':
    NJ=int(sys.argv[1]); MS=eval(sys.argv[2]); sys.argv=[sys.argv[0],'0','0','3000']
    S=[]
    with Pool(4) as p:
        for o in p.imap_unordered(collect,range(40000,40000+NJ),chunksize=8): S+=o
    print('flip states',len(S))
    T=collections.Counter(); E=[]
    with Pool(4) as p:
        for o,ex in p.imap_unordered(job,[(s,i) for i,s in enumerate(S)]): T+=o; E+=ex
    print(sorted(T.items())); [print(e) for e in E[:10]]
