import sys,collections,random
sys.path.insert(0,'/mnt/project-files/bb6/nested/closure')
import full
from mut import randtail, Wt, Xt
FR=[1,3,4,6,7,9,10,12,13]
def job(seed):
    rng=random.Random(seed); out=collections.Counter(); ex=[]
    for trial in range(25):
        b=rng.choice([2,2,2,4,6]); n=rng.randint(0,12)
        ds=[b]+[rng.choice([1,1,1,1,3,5]) for _ in range(n)]
        front=Wt(rng.choice(FR))
        s=('C',rng.choice([3,9,15]),ds,front+randtail(rng)); inph=False
        try:
            for it in range(1200):
                nx=full.fstep(s)
                if s[0]=='C':
                    if s[1]%6==3 and nx[1]%6==0: inph=True
                    elif not inph: out['noflip']+=1; break
                    if inph and s[3].startswith('0010110') and s[2] and all(d%2 for d in s[2]) and s[1]%6==0:
                        out['XNEST']+=1; ex.append((ds,front)); break
                    if inph and nx[0]=='Yg': out['nest_ok']+=1; break
                    if inph and nx[1]%6==3: out['flipback']+=1; break
                s=nx
            else: out['timeout_end' if len(s[3].rstrip('0'))<=6 else 'timeout_mid']+=1
        except full.Halt: out['HALT']+=1; ex.append(('HALT',ds,front))
        except Exception: out['EXC']+=1
    return out,ex
if __name__=='__main__':
    from multiprocessing import Pool
    T=collections.Counter(); E=[]; FR[:]=eval(sys.argv[2])
    with Pool(4) as p:
        for o,ex in p.imap_unordered(job,range(int(sys.argv[1]))): T+=o; E+=ex
    print(sorted(T.items())); [print(e) for e in E[:12]]
