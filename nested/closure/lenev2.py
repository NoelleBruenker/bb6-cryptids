import collections,random
from multiprocessing import Pool
from full import fstep, Halt
from lenev import W
def run(job):
    st,N=job; age=None; Ls=[]; out=[]
    try:
        for it in range(N):
            if st[0]=='Yg' and st[1]==3 and all(d==0 for d in st[2]) and len(st[2])%2==1:
                if Ls: out.append(Ls)
                age=0; Ls=[]
            if st[0]=='C' and age is not None: Ls.append(len(st[2]))
            st=fstep(st)
    except Exception: pass
    if Ls: out.append(Ls)
    return out
if __name__=='__main__':
    random.seed(7); jobs=[]
    for _ in range(200):
        ds=[random.choice([1,1,1,3,3,5,7,9]) for _ in range(random.randint(1,40))]
        jobs.append((('P',random.choice([6,9,12,15,18,24,30]),ds,''),8000))
    mn=collections.defaultdict(lambda:99); maxrun=0; worst=None; lv=0
    with Pool(4) as p:
        for out in p.imap_unordered(run,jobs,chunksize=4):
            for Ls in out:
                lv+=1
                for a,L in enumerate(Ls): mn[a]=min(mn[a],L)
                r=0
                for i in range(1,len(Ls)):
                    r = r+1 if Ls[i]<Ls[i-1] else 0
                    if r>maxrun: maxrun=r; worst=Ls[max(0,i-r-3):i+2]
    print('levels',lv,'maxrun of -1:',maxrun,worst)
    print([mn[a] for a in range(0,80)])
