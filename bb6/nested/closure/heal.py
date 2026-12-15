import sys,collections,random
from multiprocessing import Pool
from full import fstep, Halt
from phi import phi
def run(job):
    st,N=job; recs=[]; open_breaks=[]; sweeps=0; halted=False
    try:
        for it in range(N):
            if st[0]=='C':
                sweeps+=1
                if st[3].startswith('0010110'):
                    p=phi(st[2])
                    if p%2==0:
                        open_breaks.append((sweeps,p,st[1]))
                    else:
                        for s0,p0,r0 in open_breaks: recs.append((p0,sweeps-s0,r0))
                        open_breaks=[]
                if all(d%2 for d in st[2]) and st[3].startswith('0010110'): recs.append(('XWRAP',st[1]))
            st=fstep(st)
    except Halt: halted=True
    for s0,p0,r0 in open_breaks: recs.append((p0,'unhealed',r0))
    return recs,halted
W=lambda n:'00'+'10'*n
if __name__=='__main__':
    random.seed(3); jobs=[]
    for _ in range(300):
        tail=''.join(W(random.choice([2,2,2,5,8]))*random.randint(0,3)+W(random.choice([1,1,4])) for _ in range(random.randint(1,3)))
        T=W(3)+W(1)+W(2)*random.randint(0,3)+W(1)+tail+W(1)
        ds=[random.choice([0,1,1,1,2,3,5]) for _ in range(random.randint(1,6))]
        jobs.append((('C',random.choice([3,3,9,6,12,18]),ds,T),5000))
    Ts=[W(1)+W(2)*3+W(1)+W(2)*2+W(1), W(1)+W(1)+W(2)*4+W(1)]
    for L in (68,69):
        fr=[0,0,0,0,1]+[0]*(L-5); ds=[1]+[2*k+1 for k in fr]
        for T in Ts: jobs.append((('C',12,ds,T),20000))
    allr=[]; halts=0
    with Pool(4) as p:
        for recs,h in p.imap_unordered(run,jobs,chunksize=4): allr+=recs; halts+=h
    br=[r for r in allr if r[0]!='XWRAP']; xw=[r for r in allr if r[0]=='XWRAP']
    print('breaks',len(br),'halts',halts,'X-front wraps',len(xw),xw[:5])
    healed=[r for r in br if r[1]!='unhealed']
    print('unhealed',sum(1 for r in br if r[1]=='unhealed'))
    print('min phi at break',min(r[0] for r in br) if br else None)
    print('max heal sweeps',max(r[1] for r in healed) if healed else None)
    c=collections.Counter((min(r[0],10**6) if r[0]<10**6 else 'big', r[1]) for r in healed)
    for k,v in sorted(c.items(),key=str)[:40]: print(k,v)
