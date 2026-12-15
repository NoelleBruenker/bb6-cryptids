import sys,collections,random
from multiprocessing import Pool
from full import fstep, Halt
from nestlog import toks
W=lambda n:'00'+'10'*n
def run(job):
    st,N=job; cnt=collections.Counter(); age=10**9; ex={}
    try:
        for it in range(N):
            if st[0]=='Yg' and st[1]==3 and all(d==0 for d in st[2]) and len(st[2])%2==1: age=0  # level start (nest)
            if st[0]=='C':
                age+=1
                if len(st[2])<=2:
                    tk=toks(st[3]); f=tk[0] if tk else 'E'
                    deep = len(tk)>1
                    a='start<=20' if age<=20 else ('top' if age>=10**8 else 'later')
                    key=(a,'deep' if deep else 'base',f if f in ('X','E') else f[0]+str(int(f[1:])%3), st[1]%6, tuple(st[2]))
                    cnt[key]+=1; ex.setdefault(key,(it,st[1],age))
            st=fstep(st)
    except Halt: cnt['HALT']+=1
    except Exception as e: cnt['EXC '+type(e).__name__]+=1
    return cnt,ex
if __name__=='__main__':
    random.seed(5); jobs=[]
    for _ in range(120):   # natural all-odd starts
        ds=[random.choice([1,1,1,3,3,5,7,9]) for _ in range(random.randint(1,40))]
        jobs.append((('P',random.choice([6,9,12,15,18,24,30]),ds,''),6000))
    for _ in range(120):   # crafted danger tapes
        tail=''.join(W(random.choice([2,2,2,5,8]))*random.randint(0,3)+W(random.choice([1,1,4])) for _ in range(random.randint(1,3)))
        T=W(3)+W(1)+W(2)*random.randint(0,3)+W(1)+tail+W(1)
        ds=[random.choice([0,1,1,1,2,3,5]) for _ in range(random.randint(1,6))]
        jobs.append((('C',random.choice([3,3,9,6,12,18]),ds,T),5000))
    tot=collections.Counter(); exs={}
    with Pool(4) as p:
        for c,e in p.imap_unordered(run,jobs,chunksize=4):
            tot.update(c)
            for k,v in e.items(): exs.setdefault(k,v)
    agg=collections.Counter()
    for k,v in tot.items():
        if isinstance(k,tuple): agg[k[:3]]+=v
        else: agg[k]+=v
    for k,v in sorted(agg.items(),key=str): print(k,v)
    print('--- deep, later:')
    for k,v in sorted(tot.items(),key=str):
        if isinstance(k,tuple) and k[0]=='later' and k[1]=='deep': print(k,v,exs[k])
