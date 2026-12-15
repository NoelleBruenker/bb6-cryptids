import collections,random,sys
from multiprocessing import Pool
from full import fstep
from phi import phi
W=lambda n:'00'+'10'*n
def job(seed):
    random.seed(seed); out=collections.Counter(); ex=[]
    tail=''.join(W(random.choice([2,2,2,5,8]))*random.randint(0,3)+W(random.choice([1,1,4,7])) for _ in range(random.randint(1,4)))
    T=W(random.choice([1,3,4]))+W(1)+W(2)*random.randint(0,3)+W(random.choice([1,4,7]))+tail+W(1)
    ds=[random.choice([0,1,1,1,2,3,5]) for _ in range(random.randint(1,6))]
    st=('C',random.choice([3,3,9,6,12,18]),ds,T)
    try:
        for it in range(int(sys.argv[2])):
            nx=fstep(st)
            if st[0]=='Yg' and nx[0]=='C' and nx[3].startswith('0010110'):
                t=nx[3][7:]; j=0
                while t.startswith('10'): t=t[2:]; j+=1
                if j%3!=0:
                    p=phi(nx[2]) if len(nx[2])<400 else 10**9; out[('X%d'%(j%3), min(p,30), nx[1]%6)]+=1
                    if len(ex)<2: ex.append((seed,it,nx[1],nx[2][-6:],j,p))
                else: out['X0']+=1
            st=nx
    except Exception as e: out['exc '+type(e).__name__]+=1
    return out,ex
if __name__=='__main__':
    T=collections.Counter(); E=[]
    with Pool(4) as p:
        for o,e in p.imap_unordered(job,range(int(sys.argv[1]))):
            T.update(o); E+=e
    for k,v in sorted(T.items(),key=str): print(k,v)
    print(E[:12])
