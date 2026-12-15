# targeted: start of an r≡0 phase: PC(6, 0^{2i+1} 1 (0^{2k}1)*, T) with T lazy over the grammar; stop at first nest / reset
import sys,collections
sys.path.insert(0,'/mnt/project-files/bb6/nested/closure')
import full
from multiprocessing import Pool
W=lambda n:'00'+'10'*n; X=lambda j:'0010110'+'10'*j; H=lambda p:'0'+'10'*p
WN=list(range(1,9)); XJ=[0,1,2]; HP=[1,2,3,4]
def menu(last):
    out=[(('W',n),W(n)) for n in WN]
    if last is None or (last[0]=='W' and last[1]%3==2): out+=[(('X',j),X(j)) for j in XJ]
    if last==('W',2): out+=[(('H',p),H(p)) for p in HP]
    if last is not None: out.append((('END',),W(1)))
    return out
LOOK=48
def dfs(st,last,ntok,ended,steps,L,S,res,path):
    while steps<S:
        T=st[3]
        if not ended and len(T)<LOOK:
            if ntok>=L: res['cut']+=1; return
            for tk,s in menu(last):
                dfs((st[0],st[1],st[2],T+s),tk,ntok+1,tk[0]=='END',steps,L,S,res,path+[tk])
            return
        if st[0]=='C' and st[2] and all(d%2 for d in st[2]) or st[0]=='C' and not st[2]:
            fr='X' if T.startswith('0010110') else T[:6]
            res['allodd_r%d_%s'%(st[1]%6, 'X' if fr=='X' else 'o')]+=1
            if fr=='X' and st[1]%6==0: res.setdefault('ex',[]).append((path,st[1],st[2][-10:]))
            if st[1]%6==0: res['phase_end_nest']+=1; return
        try: nx=full.fstep(st)
        except full.Halt: res['HALT']+=1; res.setdefault('ex',[]).append(('HALT',path)); return
        except Exception as ex: res['EXC']+=1; return
        if nx[1]%6==3 and st[1]%6==0: res['phase_end_flip']+=1; return
        st=nx; steps+=1
    res['steps']+=1
def job(a):
    i,ks,L,S=a; res=collections.Counter()
    ds=[0]*(2*i+1)
    for k in ks: ds+= [1]+[0]*(2*k)
    ds+=[1]
    dfs(('PC',6,ds,''),None,0,False,0,L,S,res,[])
    return a,res
if __name__=='__main__':
    L=int(sys.argv[1]); S=int(sys.argv[2])
    jobs=[(i,ks,L,S) for i in range(3) for ks in ([],[0],[1],[0,0],[1,0],[0,1],[2])]
    with Pool(4) as p:
        for a,res in p.imap_unordered(job,jobs):
            print(a,{k:v for k,v in res.items() if k!='ex'},res.get('ex',[])[:3],flush=True)
