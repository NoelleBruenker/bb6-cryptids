import sys,collections
sys.path.insert(0,'/mnt/project-files/bb6/nested/closure')
from hx4lib import *
import full, macro
def hp(st): return len(macro.cfg(*st)[0])
def job(seed):
    jb,meta=mk(seed); st,N=jb; out=collections.Counter(); ex=[]
    endp=hp(st)+len(st[3].rstrip('0'))
    try:
        for it in range(N):
            nx=full.fstep(st)
            if st[0]=='C' and nx[0]=='Yg': endp=hp(nx)+len(nx[3].rstrip('0'))  # new level
            if st[0]=='C' and st[1]%6==3 and nx[1]%6==0:
                d=endp-hp(nx)
                out['flip_mid' if d>8 else 'flip_end']+=1
                if d>8 and len(ex)<3: ex.append((seed,it,d,nx[2][-8:],nx[3][:40]))
            if st[0]=='C' and st[3].startswith('0010110') and st[2] and all(x%2 for x in st[2]) and st[1]%6==0: out['XNEST']+=1
            st=nx
    except full.Halt: out['HALT']+=1
    except Exception as e: out['EXC']+=1
    return out,ex
if __name__=='__main__':
    NJ=int(sys.argv[1]); sys.argv=[sys.argv[0],'0','0',sys.argv[2]]
    T=collections.Counter(); E=[]
    with Pool(4) as p:
        for o,ex in p.imap_unordered(job,range(5000,5000+NJ)): T+=o; E+=ex
    print(sorted(T.items())); [print(e) for e in E[:12]]
