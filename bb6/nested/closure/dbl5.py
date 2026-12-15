import pickle,collections,sys
sys.path.insert(0,'..')
from multiprocessing import Pool
from wcheck import run
cases=pickle.load(open('../dbl4.pkl','rb'))
W=lambda n:'00'+'10'*n
uniq={}
for m,f in cases: uniq[(m,tuple(f))]=1
jobs=[]
for (m,f) in uniq:
    j=(m-1)//2; r=6*j+6
    for k0 in (0,1,2):
        ds=[2*k0+1]+[2*k+1 for k in f]
        for T in ['0010', W(1)+W(2)*3+W(1)+W(2)*2+W(1), W(1)+W(4)+W(2)*2+W(1), W(1)+W(1)+W(2)*4+W(1), W(1)+W(2)+W(4)+W(2)*3+W(1)+W(1)]:
            jobs.append((('C',r,ds,T),20000))
print(len(jobs),flush=True)
tot=collections.Counter(); exs={}
with Pool(4) as p:
    for s,e in p.imap_unordered(run,jobs,chunksize=2):
        tot.update(s)
        for k,v in e.items(): exs.setdefault(k,v)
for k,v in sorted(tot.items(),key=str): print(k,v,str(exs.get(k,''))[:200])
