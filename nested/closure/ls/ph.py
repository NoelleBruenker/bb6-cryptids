import sys,collections,re
sys.path.insert(0,'/mnt/project-files/bb6/nested/closure')
from hx4lib import *
import full
from ex4 import ftoks
def fk(T):
    if T.startswith('0010110'): return 'X'
    t=ftoks(T,2); return ''.join('%s%s'%(a,b) for a,b in t)
def job(seed):
    jb,meta=mk(seed); st,N=jb; phases=[]; cur=None; c=0
    try:
        for it in range(N):
            nx=full.fstep(st)
            if st[0]=='C':
                c+=1
                if cur is not None: cur['tr'].append((c-cur['c0'],fk(st[3]),st[2][:3],len(st[2])))
                if st[1]%6==3 and nx[1]%6==0:
                    cur={'seed':seed,'c0':c,'ds':nx[2],'T':ftoks(st[3],10),'tr':[]}
                elif cur is not None and (nx[0]=='Yg' and st[1]%6==0 and all(d%2 for d in st[2]) or nx[1]%6==3):
                    cur['end']=('nest' if nx[1]%6!=3 or nx[0]=='Yg' else 'flip',c-cur['c0'],fk(st[3])); phases.append(cur); cur=None
            st=nx
    except Exception: pass
    return phases
if __name__=='__main__':
    NJ=int(sys.argv[1]); sys.argv=[sys.argv[0],'0','0',sys.argv[2]]
    P=[]
    with Pool(4) as p:
        for o in p.imap_unordered(job,range(9000,9000+NJ)): P+=o
    print(len(P), collections.Counter(p['end'][0] for p in P), collections.Counter(p['end'][2] for p in P))
    xs=[p for p in P if any(t[1]=='X' for t in p['tr'])]
    print('phases passing X:',len(xs))
    for p in xs[:6]:
        print('---',p['seed'],p['ds'],p['T'][:6],p['end'])
        for t in p['tr'][:60]: print('   ',t)
