import collections,random,sys
from multiprocessing import Pool
from full import fstep
from lenev import W
from nestlog import toks
def run(job):
    st,N=job; lv=None; out=[]
    try:
        for it in range(N):
            if st[0]=='Yg' and st[1]==3 and all(d==0 for d in st[2]) and len(st[2])%2==1:
                if lv and not lv['done']: out.append(('unfinished',lv['j'],lv['sw']))
                lv={'j':(len(st[2])-1)//2,'T0':st[3],'n0':len(st[3]),'minT':len(st[3]),'sw':0,'done':False}
            if lv and not lv['done']:
                lv['minT']=min(lv['minT'],len(st[3]))
                if st[0]=='C':
                    lv['sw']+=1
                    if len(st[2])>=4:
                        cons=lv['n0']-lv['minT']; pref=lv['T0'][:cons]
                        out.append(('ok',lv['j'],lv['sw'],cons,len(toks(pref)) if pref else 0,lv['T0'][:cons+6]))
                        lv['done']=True
            st=fstep(st)
    except Exception as e: out.append(('exc',type(e).__name__))
    return out
if __name__=='__main__':
    random.seed(int(sys.argv[1])); jobs=[]
    for _ in range(150):
        ds=[random.choice([1,1,1,3,3,5,7,9]) for _ in range(random.randint(1,40))]
        jobs.append((('P',random.choice([6,9,12,15,18,24,30]),ds,''),8000))
    for _ in range(150):
        tail=''.join(W(random.choice([2,2,2,5,8]))*random.randint(0,3)+W(random.choice([1,1,4])) for _ in range(random.randint(1,3)))
        T=W(3)+W(1)+W(2)*random.randint(0,3)+W(1)+tail+W(1)
        ds=[random.choice([0,1,1,1,2,3,5]) for _ in range(random.randint(1,6))]
        jobs.append((('C',random.choice([3,3,9,6,12,18]),ds,T),6000))
    R=collections.Counter(); mx=collections.defaultdict(int); ex={}
    with Pool(4) as p:
        for out in p.imap_unordered(run,jobs,chunksize=4):
            for o in out:
                if o[0]=='ok':
                    j=o[1]; R[('ok',j)]+=1
                    for i,nm in ((2,'sw'),(3,'chars'),(4,'words')):
                        if o[i]>mx[(j,nm)]: mx[(j,nm)]=o[i]; ex[(j,nm)]=o
                else: R[o[:2]]+=1
    print(sorted(R.items(),key=str))
    for k in sorted(mx): print(k,mx[k],ex[k][5][:80])
