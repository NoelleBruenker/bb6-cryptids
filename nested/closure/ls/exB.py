# exhaustive (B): flips C(r=3, [b]+odds) at front W_n (n%3!=2), all lazy grammar tails to depth L; look for X-front nests
import sys,collections,itertools
sys.path.insert(0,'/mnt/project-files/bb6/nested/closure')
import full
from multiprocessing import Pool
W=lambda n:'00'+'10'*n; X=lambda j:'0010110'+'10'*j; H=lambda p:'0'+'10'*p
WN=list(range(1,9)); XJ=[0,1,2,3]; HP=[1,2,3]
def menu(last):
    out=[(('W',n),W(n)) for n in WN]
    if last[0]=='W' and last[1]%3==2: out+=[(('X',j),X(j)) for j in XJ]
    if last==('W',2): out+=[(('H',p),H(p)) for p in HP]
    out.append((('END',),W(1)))
    return out
LOOK=48
def dfs(st,last,ntok,ended,steps,L,S,res,path,inph):
    while steps<S:
        T=st[3]
        if not ended and len(T)<LOOK:
            if ntok>=L: res['cut']+=1; return
            for tk,s in menu(last):
                dfs((st[0],st[1],st[2],T+s),tk,ntok+1,tk[0]=='END',steps,L,S,res,path+[tk],inph)
            return
        try: nx=full.fstep(st)
        except full.Halt: res['HALT']+=1; res.setdefault('ex',[]).append(('HALT',path)); return
        except Exception: res['EXC']+=1; return
        if st[0]=='C':
            if not inph:
                if st[1]%6==3 and nx[1]%6==0: inph=True
                else: res['noflip']+=1; return
            else:
                if T.startswith('0010110') and st[2] and all(d%2 for d in st[2]) and st[1]%6==0:
                    res['XNEST']+=1; res.setdefault('ex',[]).append((path,st[2][-6:])); return
                if nx[0]=='Yg': res['nest_ok']+=1; return
                if nx[1]%6==3: res['flipback']+=1; return
        st=nx; steps+=1
    res['steps']+=1
def job(a):
    b,F,n,L,S=a; res=collections.Counter()
    dfs(('C',3,[b]+list(F),W(n)),('W',n),0,False,0,L,S,res,[('W',n)],False)
    return a,res
if __name__=='__main__':
    L=int(sys.argv[1]); S=int(sys.argv[2]); FL=int(sys.argv[3])
    Fs=[F for l in range(FL+1) for F in itertools.product([1,3,5],repeat=l)]
    jobs=[(b,F,n,L,S) for b in (2,4) for F in Fs for n in (1,3,4,6,7)]
    tot=collections.Counter(); ex=[]
    with Pool(4) as p:
        for a,res in p.imap_unordered(job,jobs,chunksize=4):
            e=res.pop('ex',[]); tot+=res; ex+=[(a[:3],x) for x in e]
    print(len(jobs),sorted(tot.items())); [print(x) for x in ex[:10]]
