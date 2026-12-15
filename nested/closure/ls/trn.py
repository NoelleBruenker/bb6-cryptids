import sys,collections,pickle
sys.path.insert(0,'/mnt/project-files/bb6/nested/closure')
from hx4lib import *
import full, macro
from fpar import fpar
from ph import fk
def fr(T):
    if T.startswith('0010110'): return 'X'
    if T.rstrip('0') in ('001','00101'): return 'END'
    return fk(T)[:4]
def job(seed):
    jb,meta=mk(seed); st,N=jb; out=collections.Counter(); inph=False; prev=None; ex=[]
    try:
        for it in range(N):
            nx=full.fstep(st)
            if st[0]=='C':
                if inph:
                    D=st[2]; O=macro.step(st)[2] if True else None
                    tD=fpar(D)[0]; tO=fpar(O)[0]
                    if prev is not None:
                        pf,pO,ptO=prev
                        if D[:len(pO)]==pO: A=tuple(D[len(pO):]); kind='app'
                        else: A=('MOD',tuple(pO[-3:]),tuple(D[-4:])); kind='mod'
                        key=(pf,fr(st[3]),A if len(str(A))<40 else 'long', 'tO=%d'%ptO,'tD=%d'%tD)
                        out[key]+=1
                    out[('step', 'T-1 ok' if (tD+1)%2==tO or all(d%2 for d in D) else 'T-1 BAD')]+=1
                    prev=(fr(st[3]),O,tO)
                if st[1]%6==3 and nx[1]%6==0: inph=True; prev=None
                elif nx[1]%6==3 or nx[0]=='Yg': inph=False; prev=None
            st=nx
    except Exception as e: out[('EXC',repr(e)[:40])]+=1
    return out
if __name__=='__main__':
    P=pickle.load(open('ph3_30000.pkl','rb')); seeds=sorted(set(p['seed'] for p in P))
    sys.argv=[sys.argv[0],'0','0','3000']
    T=collections.Counter()
    with Pool(4) as p:
        for o in p.imap_unordered(job,seeds): T+=o
    for k,v in sorted(T.items(),key=lambda x:-x[1]):
        if 'END' in k[:2] and k[0]==k[1]: continue
        print(v,k)
