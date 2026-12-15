import sys,itertools,collections
from multiprocessing import Pool
from full import fstep, Halt
W=lambda n:'00'+'10'*n
def run(job):
    st,N=job
    try:
        for it in range(N): st=fstep(st)
    except Halt as h: return ('HALT',job[0])
    except Exception as e: return ('EXC '+type(e).__name__,job[0])
    return ('ok',None)
if __name__=='__main__':
    jobs=[]
    sizes=[1,2,3,4,5,7,8]
    for j in range(0,3):
        for L in range(0,3):
            for D in itertools.product([1,3,5,7],repeat=L):
                for n in range(1,4):
                    for ws in itertools.product(sizes,repeat=n):
                        T=''.join(W(w) for w in ws)+W(1)
                        jobs.append((('C',6*j+6,list(D),T),300))
                        jobs.append((('C',6*j+6,list(D),'0010110'+T[4:] if ws[0]>=2 else T),300))  # X-front variant
    print(len(jobs),flush=True)
    tot=collections.Counter(); halts=[]
    with Pool(4) as p:
        for r,s in p.imap_unordered(run,jobs,chunksize=32):
            tot[r]+=1
            if r=='HALT': halts.append(s)
    print(dict(tot)); print(halts[:10])
