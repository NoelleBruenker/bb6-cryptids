import collections,random,sys
from multiprocessing import Pool
from full import fstep
from phi import phi
def job(seed):
    random.seed(seed); out=collections.Counter(); ex=[]
    ds=[random.choice([1,1,1,3,3,5,7,9]) for _ in range(random.randint(1,60))]
    st=('P',random.choice([6,9,12,15,18,24,30]),ds,'')
    try:
        for it in range(int(sys.argv[2])):
            nx=fstep(st)
            if st[0]=='Yg' and nx[0]=='C' and nx[3].startswith('0010110'):
                t=nx[3][7:]; j=0
                while t.startswith('10'): t=t[2:]; j+=1
                if j%3==2:
                    p=phi(nx[2]); out[('Xc2', min(p,30), nx[1]%6)]+=1
                    if len(ex)<3: ex.append((nx[1],nx[2][-6:],j,p))
                else: out[('Xother',j%3)]+=1
            st=nx
    except Exception as e: out['exc']+=1
    return out,ex
if __name__=='__main__':
    T=collections.Counter(); E=[]
    with Pool(4) as p:
        for o,e in p.imap_unordered(job,range(int(sys.argv[1]))):
            T.update(o); E+=e
            if o: print(dict(o),e[:1],flush=True)
    for k,v in sorted(T.items(),key=str): print(k,v)
    print(E[:10])
