import sys,collections,random,re
sys.path.insert(0,'/mnt/project-files/bb6/nested/closure')
from multiprocessing import Pool
from full import fstep, Halt
W=lambda n:'00'+'10'*n
X=lambda j:'0010110'+'10'*j
H=lambda p:'0'+'10'*p
def front(T):
    if T.startswith('0010110'): return 'X'
    m=re.match(r'00((?:10)*)',T+'0000'); n=len(m.group(1))//2
    rest=T[m.end():]
    nxt='E' if rest.strip('0')=='' else ('W' if rest.startswith('00') else 'o')
    return 'W%d%s'%(n if n<4 else 4+n%3, nxt)
def run(job):
    st,N=job; out=collections.Counter()
    try:
        for it in range(N):
            if st[0]=='C':
                nx=fstep(st)
                if nx[0]=='PC' and nx[2] and all(d%2 for d in nx[2]): out[front(st[3])]+=1
                st=nx; continue
            st=fstep(st)
    except Halt: out['HALT']+=1
    except Exception as e: out['EXC']+=1
    return out
if __name__=='__main__':
    random.seed(int(sys.argv[1])); jobs=[]
    toks=[lambda:W(random.randint(1,14)), lambda:W(random.choice([1,2,2,2,4,5])), lambda:X(random.randint(0,6)), lambda:H(random.randint(1,8))]
    for _ in range(int(sys.argv[2])):
        T=''.join(random.choice(toks)() for _ in range(random.randint(1,14)))+W(1)
        j=random.randint(0,4); ks=[random.choice([0,0,0,1,2,3]) for _ in range(random.randint(1,12))]
        words=''.join('00'+'10'*(3*k+2) for k in ks)
        jobs.append((('Yg',3,[0]*(2*j+1),('0'+words+T)[4:]),int(sys.argv[3])))
    tot=collections.Counter()
    with Pool(4) as p:
        for o in p.imap_unordered(run,jobs,chunksize=2): tot+=o
    print(sorted(tot.items()))
