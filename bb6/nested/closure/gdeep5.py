import sys
from multiprocessing import Pool
exec(open('gdeep4.py').read().split("if __name__")[0])
import collections
def job2(args):
    r,ds,N=args
    st=('P',r,ds,''); out=[]; Wb=0
    for it in range(N):
        if st[0]=='C':
            cl=classes(st[3]); s=''.join(cl)+'E'
            if not G.match(s): out.append((it,s[:50],cl.count('W1')))
            if cl and cl[0]=='X' and not phi_odd(st[2]): Wb+=1
        st=step(st)
        if st is None: return (r,ds[:8],len(ds),'NONE',out[:3],Wb)
    return (r,ds[:8],len(ds),len(out),out[:3],Wb)
if __name__=='__main__':
    jobs=[(r,[1]*a+[d]+[1]*b,3000) for r in (6,12,18) for a in range(1,9) for d in (3,5,7) for b in range(20,100,15)]
    print(len(jobs),flush=True)
    tot=0
    with Pool(4) as p:
        for res in p.imap_unordered(job2,jobs,chunksize=4):
            if res[3] or res[5]: print(res,flush=True); tot+=1
    print('done, flagged',tot)
