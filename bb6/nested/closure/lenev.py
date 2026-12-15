import sys,collections,random
from multiprocessing import Pool
from full import fstep, Halt
from nestlog import toks
W=lambda n:'00'+'10'*n
def run(job):
    st,N=job; age=None; prev=None; dl=collections.Counter(); minlen=collections.defaultdict(lambda:99); shr=collections.Counter(); ex={}
    try:
        for it in range(N):
            if st[0]=='Yg' and st[1]==3 and all(d==0 for d in st[2]) and len(st[2])%2==1: age=0; prev=None
            if st[0]=='C' and age is not None:
                age+=1; L=len(st[2])
                b=min(age,60)//5*5
                minlen[b]=min(minlen[b],L)
                if prev is not None:
                    d=L-prev[0]; dl[(age>20,d)]+=1
                    if d<0 and age>20:
                        k=(tuple(prev[1][-4:]),tuple(st[2][-4:]),len(prev[1]));shr[k[:2]]+=1; ex.setdefault(k[:2],(prev[1],st[2],age))
                prev=(L,list(st[2]))
            st=fstep(st)
    except Halt: dl['HALT']+=1
    except Exception as e: dl['EXC '+type(e).__name__]+=1
    return dl,dict(minlen),shr,ex
if __name__=='__main__':
    random.seed(5); jobs=[]
    for _ in range(120):
        ds=[random.choice([1,1,1,3,3,5,7,9]) for _ in range(random.randint(1,40))]
        jobs.append((('P',random.choice([6,9,12,15,18,24,30]),ds,''),6000))
    for _ in range(120):
        tail=''.join(W(random.choice([2,2,2,5,8]))*random.randint(0,3)+W(random.choice([1,1,4])) for _ in range(random.randint(1,3)))
        T=W(3)+W(1)+W(2)*random.randint(0,3)+W(1)+tail+W(1)
        ds=[random.choice([0,1,1,1,2,3,5]) for _ in range(random.randint(1,6))]
        jobs.append((('C',random.choice([3,3,9,6,12,18]),ds,T),5000))
    D=collections.Counter(); M={}; S=collections.Counter(); E={}
    with Pool(4) as p:
        for dl,ml,sh,ex in p.imap_unordered(run,jobs,chunksize=4):
            D.update(dl); S.update(sh)
            for k,v in ml.items(): M[k]=min(M.get(k,99),v)
            for k,v in ex.items(): E.setdefault(k,v)
    print('len deltas',sorted(D.items(),key=str))
    print('min len by age bucket',sorted(M.items()))
    print('shrink kinds (age>20):')
    for k,v in S.most_common(15): print(v,k,E[k][2],E[k][0][-8:],'->',E[k][1][-8:])
