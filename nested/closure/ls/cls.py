import sys,collections,random,re
sys.path.insert(0,'/mnt/project-files/bb6/nested/closure')
import full
from fpar import fpar
from mut import randtail, Wt
tok=re.compile(r'0010110((?:10)*)|00((?:10)+)|0((?:10)*)')
def cls(T):
    out=[];i=0
    for _ in range(3):
        m=tok.match(T,i)
        if not m or m.end()==i: out.append('?'); break
        if m.group(1) is not None: out.append('X%d'%min(len(m.group(1))//2,1))
        elif m.group(2) is not None:
            n=len(m.group(2))//2; out.append('W%d'%n if n<=2 else 'W%s%d'%('b',n%3))
        else: out.append('H')
        i=m.end()
    if T[i:].strip('0')=='': out.append('E')
    return '.'.join(out[:3])
def job(seed):
    rng=random.Random(seed); out=collections.Counter()
    for trial in range(25):
        b=rng.choice([2,2,4]); ds=[b]+[rng.choice([1,1,1,3,5]) for _ in range(rng.randint(0,10))]
        s=('C',3,ds,Wt(rng.choice([1,1,3,4,6,7]))+randtail(rng)); inph=False
        try:
            for it in range(1500):
                nx=full.fstep(s)
                if s[0]=='C':
                    if not inph:
                        if s[1]%6==3 and nx[1]%6==0: inph=True
                        else: break
                    else:
                        if s[3].rstrip('0') in ('001','00101') : break
                        t=fpar(s[2])[0]
                        c='X' if s[3].startswith('0010110') else cls(s[3])
                        out[(c,t)]+=1
                        if nx[0]=='Yg' or nx[1]%6==3: break
                s=nx
        except Exception: pass
    return out
if __name__=='__main__':
    from multiprocessing import Pool
    T=collections.Counter()
    with Pool(4) as p:
        for o in p.imap_unordered(job,range(int(sys.argv[1]))): T+=o
    keys=sorted(set(k[0] for k in T))
    for k in keys: print(k, 'even',T[(k,0)],'odd',T[(k,1)], '' if T[(k,0)]*T[(k,1)]==0 else 'MIXED')
