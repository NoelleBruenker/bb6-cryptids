import sys,collections,random
sys.path.insert(0,'/mnt/project-files/bb6/nested/closure')
from multiprocessing import Pool
from full import fstep, Halt
W=lambda n:'00'+'10'*n
X=lambda j:'0010110'+'10'*j
H=lambda p:'0'+'10'*p
def run(job):
    st,N=job; out=collections.Counter(); ex=None
    try:
        for it in range(N):
            if st[0]=='C':
                ao=bool(st[2]) and all(d%2 for d in st[2])
                xf=st[3].startswith('0010110')
                if ao and xf:
                    out['XAO_r%d'%(st[1]%6)]+=1
                    if ex is None: ex=(it,st[1],st[2][:10],st[3][:30])
                if ao and st[1]%6==0 and st[1]>=6 and not xf: out['nest_nonX']+=1; break
            st=fstep(st)
    except Halt: out['HALT']+=1
    except Exception as e: out['EXC']+=1
    return out,ex
if __name__=='__main__':
    random.seed(int(sys.argv[1])); jobs=[]
    toks=[lambda:W(random.randint(1,14)), lambda:W(random.choice([1,2,2,2,4,5])), lambda:X(random.randint(0,6)), lambda:H(random.randint(1,8))]
    for _ in range(int(sys.argv[2])):
        T=''.join(random.choice(toks)() for _ in range(random.randint(1,14)))+W(1)
        j=random.randint(0,4); ks=[random.choice([0,0,0,1,2,3]) for _ in range(random.randint(1,12))]
        words=''.join('00'+'10'*(3*k+2) for k in ks)
        full='0'+words+T
        jobs.append((('Yg',3,[0]*(2*j+1),full[4:]),int(sys.argv[3])))
    tot=collections.Counter(); exs=[]
    with Pool(4) as p:
        for o,ex in p.imap_unordered(run,jobs,chunksize=2):
            tot+=o
            if ex: exs.append(ex)
    print(tot); [print(e) for e in exs[:6]]
