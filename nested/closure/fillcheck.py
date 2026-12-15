"""FILL convention check: every window leaf's verdict and macro trajectory (up to the verdict) must not depend on what follows the prefix.
Re-run each leaf with several different continuations in place of FILL = W1^4 and compare verdict and the sequence of (kind, r, digits)."""
import sys,collections,random
sys.argv=['x','12','4','10','1','14']
import period, cert
a=cert.a
from multiprocessing import Pool
W=lambda n:'00'+'10'*n
FILLS=[W(1)*4, W(2)*5, W(5)+W(3)+W(7), '0'+'10'*4+W(1)*2, W(13)+W(1), W(4)+W(2)*3+W(1)]
def sig(j,h,ws,F):
    old=a.FILL; a.FILL=F
    try: v,seq=cert.traj(j,h,ws)
    finally: a.FILL=old
    return v,[(s[0],s[1],s[2]) for s in seq]
def job(jh):
    j,h=jh; R=collections.Counter(); bad=[]
    for ws,v in period.leaves(j,h):
        base=sig(j,h,ws,FILLS[0])
        for F in FILLS[1:]:
            o=sig(j,h,ws,F)
            if o[0]!=base[0] or o[1][:-1]!=base[1][:-1]: R['DIFF']+=1; bad.append((ws,F[:12],o[0],base[0])); break
        else: R['same']+=1
    return j,h,dict(R),bad[:2]
if __name__=='__main__':
    with Pool(4) as p:
        for r in p.imap_unordered(job,[(j,h) for j in (0,1,2) for h in range(6)]): print(r,flush=True)
