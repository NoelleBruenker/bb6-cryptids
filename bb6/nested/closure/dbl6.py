import pickle,collections,sys
from multiprocessing import Pool
from wcheck import run as wrun
from hunt3 import run as hrun
exec(open('dbl5.py').read().split("print(len(jobs)")[0])
def f(job):
    s,e=wrun((job[0],20000))
    return job, s.get('W_BAD',0)
if __name__=='__main__':
    with Pool(4) as p: res=p.map(f,jobs)
    bad=[j for j,w in res if w]
    print('W_BAD jobs',len(bad),flush=True)
    for j in bad: print(j[0][1],j[0][2][:4],len(j[0][2]),j[0][3][:40],flush=True)
    with Pool(4) as p: res2=p.map(hrun,[(j[0],400000) for j in bad])
    for (s,e),j in zip(res2,bad): print(dict(s),str(e)[:300],flush=True)
