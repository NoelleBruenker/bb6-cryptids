import sys,collections,pickle
sys.path.insert(0,'/mnt/project-files/bb6/nested'); sys.path.insert(0,'/mnt/project-files/bb6/nested/closure')
from hx4lib import *
import full
from fpar import fpar
from ph import fk
def job(seed):
    jb,meta=mk(seed); st,N=jb; out=collections.Counter(); inph=False; ex=[]
    try:
        for it in range(N):
            nx=full.fstep(st)
            if st[0]=='C':
                if inph:
                    t=fpar(st[2])[0]; isX=st[3].startswith('0010110')
                    f=('W1end' if st[3].rstrip('0')=='001' else fk(st[3])[:4]) if not isX else 'X'
                    ok=(t%2==1)==isX
                    out[(f,'ok' if ok else 'BAD')]+=1
                    if not ok and len(ex)<3: ex.append((seed,it,f,t,st[2][:8],len(st[2])))
                if st[1]%6==3 and nx[1]%6==0: inph=True
                elif nx[1]%6==3 or nx[0]=='Yg': inph=False
            st=nx
    except Exception: pass
    return out,ex
if __name__=='__main__':
    P=pickle.load(open('ph3_30000.pkl','rb')); seeds=sorted(set(p['seed'] for p in P))
    sys.argv=[sys.argv[0],'0','0','3000']
    T=collections.Counter(); E=[]
    with Pool(4) as p:
        for o,ex in p.imap_unordered(job,seeds): T+=o; E+=ex
    for k,v in sorted(T.items(),key=str): print(v,k)
    for e in E[:10]: print(e)
