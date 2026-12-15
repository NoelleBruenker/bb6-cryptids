import sys,collections
from multiprocessing import Pool
from full import fstep, Halt
from phi import phi
from wcheck import phi_odd
def run(job):
    i,st,N=job; out=collections.Counter(); first_bad=None; xwraps=[]
    minphi_bad=None
    try:
        for it in range(N):
            if st[0]=='C' and st[3].startswith('0010110'):
                p=phi(st[2])
                if p%2==0:
                    out['Xfront_even']+=1
                    minphi_bad=p if minphi_bad is None else min(minphi_bad,p)
                    if first_bad is None: first_bad=(it,st[1],st[2][-10:],p)
                if p==0: xwraps.append((it,st[1],st[2][:8],len(st[2]),st[3][:30]))
            st=fstep(st)
    except Halt as h: out['HALT']+=1
    return i,dict(out),first_bad,minphi_bad,xwraps[:5]
W=lambda n:'00'+'10'*n
jobs=[]
Ts=[W(1)+W(2)*3+W(1)+W(2)*2+W(1), W(1)+W(1)+W(2)*4+W(1)]
for L in (68,69):
    fr=[0,0,0,0,1]+[0]*(L-5); ds=[1]+[2*k+1 for k in fr]
    for T in Ts: jobs.append((len(jobs),('C',12,ds,T),int(sys.argv[1])))
with Pool(4) as p:
    for r in p.imap_unordered(run,jobs): print(r,flush=True)
