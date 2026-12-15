import sys,random,collections
from multiprocessing import Pool
import full
from full import fstep, Halt
exec(open('heal.py').read().split("if __name__")[0])
def run3(job):
    st,N=job; ys=collections.Counter(); ex=None
    full.FB.clear()
    try:
        for it in range(N):
            if st[0]=='Yg' and st[1]!=3: ys[('Yg r',st[1],tuple(st[2][:3]),st[3][:4])]+=1
            st=fstep(st)
    except Halt: return 'HALT',dict(full.FB),dict(ys)
    return it,dict(full.FB),dict(ys)
if __name__=='__main__':
    random.seed(3); jobs=[]
    for _ in range(300):
        tail=''.join(W(random.choice([2,2,2,5,8]))*random.randint(0,3)+W(random.choice([1,1,4])) for _ in range(random.randint(1,3)))
        T=W(3)+W(1)+W(2)*random.randint(0,3)+W(1)+tail+W(1)
        ds=[random.choice([0,1,1,1,2,3,5]) for _ in range(random.randint(1,6))]
        jobs.append((('C',random.choice([3,3,9,6,12,18]),ds,T),20000))
    import heal2
    with Pool(4) as p: res=p.map(heal2.run2,[(j[0],5000) for j in jobs],chunksize=4)
    hits=[(s,N) for (s,h),(_,N) in zip(res,jobs) if h]
    with Pool(4) as p:
        for r in p.imap(run3,hits): print(str(r)[:400],flush=True)
