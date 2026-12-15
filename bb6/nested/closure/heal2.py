import sys,random
from multiprocessing import Pool
from full import fstep, Halt
from macro import cfg
exec(open('heal.py').read().split("if __name__")[0])
def run2(job):
    st0,N=job; st=st0
    try:
        for it in range(N):
            if st[0]=='C' and st[3].startswith('0010110') and all(d%2 for d in st[2]) and st[1]%6==0 and st[1]>=6:
                return st0,(it,st[1],st[2][:6],len(st[2]),st[3][:24])
            st=fstep(st)
    except Halt: return st0,'HALT'
    return st0,None
if __name__=='__main__':
    random.seed(3); jobs=[]
    for _ in range(300):
        tail=''.join(W(random.choice([2,2,2,5,8]))*random.randint(0,3)+W(random.choice([1,1,4])) for _ in range(random.randint(1,3)))
        T=W(3)+W(1)+W(2)*random.randint(0,3)+W(1)+tail+W(1)
        ds=[random.choice([0,1,1,1,2,3,5]) for _ in range(random.randint(1,6))]
        jobs.append((('C',random.choice([3,3,9,6,12,18]),ds,T),5000))
    with Pool(4) as p: res=p.map(run2,jobs,chunksize=4)
    hits=[(s,h) for s,h in res if h]
    print('X-front nests in',len(hits),'tapes')
    for i,(s,h) in enumerate(hits):
        print(i,s[1],s[2],s[3][:40],'->',h)
        l,stt,r=cfg(*s)
        open('/home/claude/w/c/xn%d.txt'%i,'w').write('%s %d %d\n'%(l+r,len(l),'ABCDEF'.index(stt)))
