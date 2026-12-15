import sys,collections,random
sys.path.insert(0,'/mnt/project-files/bb6/nested/closure')
from multiprocessing import Pool
from full import fstep, Halt
from phi import phi
W=lambda n:'00'+'10'*n
def run(job):
    st,N=job; recs=[]; open_breaks=[]; sweeps=0; halted=False
    try:
        for it in range(N):
            if st[0]=='C':
                sweeps+=1
                if st[3].startswith('0010110'):
                    p=phi(st[2])
                    if p%2==0: open_breaks.append((sweeps,p,st[1],len(st[2])))
                    else:
                        for s0,p0,r0,l0 in open_breaks: recs.append((p0,sweeps-s0,r0,l0))
                        open_breaks=[]
                    if st[2] and all(d%2 for d in st[2]) and st[1]%6==0: recs.append(('XNEST',st[1],len(st[2])))
            st=fstep(st)
    except Halt: halted=True
    except Exception as e: recs.append(('EXC',str(e)[:40]))
    for s0,p0,r0,l0 in open_breaks: recs.append((p0,'unhealed',r0,l0))
    return recs,halted
if __name__=='__main__':
    random.seed(int(sys.argv[1])); jobs=[]
    for _ in range(int(sys.argv[2])):
        tail=''.join(W(random.choice([2,2,2,5,8]))*random.randint(0,3)+W(random.choice([1,1,4,7])) for _ in range(random.randint(1,4)))
        T=random.choice([W(3)+W(1)+W(2)*random.randint(0,3)+W(1), W(1), W(4), W(1)+W(2)*random.randint(1,5)+W(1)])+tail+W(1)
        j=random.randint(0,3); ks=[random.choice([0,0,0,1,2,3]) for _ in range(random.randint(1,12))]
        words=''.join('00'+'10'*(3*k+2) for k in ks)
        full='0'+words+T
        jobs.append((('Yg',3,[0]*(2*j+1),full[4:]),int(sys.argv[3])))
    allr=[]; halts=0
    with Pool(4) as p:
        for recs,h in p.imap_unordered(run,jobs,chunksize=2): allr+=recs; halts+=h
    br=[r for r in allr if r[0] not in ('XNEST','EXC')]
    print('jobs',len(jobs),'breaks',len(br),'halts',halts,'xnests',sum(1 for r in allr if r[0]=='XNEST'),'exc',[r for r in allr if r[0]=='EXC'][:3])
    print('unhealed',sum(1 for r in br if r[1]=='unhealed'))
    c=collections.Counter((r[0] if r[0]<100 else '>=100', r[1] if r[1]=='unhealed' or r[1]<10 else '>=10') for r in br)
    for k,v in sorted(c.items(),key=str)[:40]: print(k,v)
