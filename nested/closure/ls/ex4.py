# exhaustive DFS over token tapes (lazy) from level starts; look for L* violations / halts
import sys,collections
sys.path.insert(0,'/mnt/project-files/bb6/nested/closure')
import full
from multiprocessing import Pool
W=lambda n:'00'+'10'*n; X=lambda j:'0010110'+'10'*j; H=lambda p:'0'+'10'*p
WN=list(range(1,9)); XJ=[0,1,2]; HP=[1,2,3,4]
def menu(last):
    out=[(('W',n),W(n)) for n in WN]
    if last and last[0]=='W' and last[1]%3==2: out+=[(('X',j),X(j)) for j in XJ]
    if last==('W',2): out+=[(('H',p),H(p)) for p in HP]
    out.append((('END',),W(1)))
    return out
def isW1word(T): return T.startswith('00100') and T[4:].strip('0')!=''
def bad(ds):
    i=len(ds)
    while i>0 and ds[i-1]==1: i-=1
    return i>0 and ds[i-1]==0 and all(d%2 for d in ds[:i-1])
LOOK=48
import re
tok=re.compile(r'0010110((?:10)*)|00((?:10)+)|0((?:10)+)')
def ftoks(T,n=4):
    out=[];i=0
    while i<len(T) and len(out)<n:
        m=tok.match(T,i)
        if not m: out.append(('?',T[i:i+6])); break
        if m.group(1) is not None: out.append(('X',len(m.group(1))//2))
        elif m.group(2) is not None: out.append(('W',len(m.group(2))//2))
        else: out.append(('H',len(m.group(3))//2))
        i=m.end()
    return tuple(out)
def dfs(st,last,ntok,ended,steps,L,S,res,path):
    while steps<S:
        T=st[3]
        if not ended and len(T)<LOOK:
            if ntok>=L: res['cut']+=1; return
            for tk,s in menu(last):
                e=tk[0]=='END'
                dfs((st[0],st[1],st[2],T+s),tk,ntok+1,e,steps,L,S,res,path+[tk])
            return
        if st[0]=='C' and isW1word(T) and bad(st[2]):
            res['VIOL%d'%(st[1]%6)]+=1
            if st[1]%6==0: res.setdefault('ex',[]).append((path,st[1],st[2][-10:],T[:30]))
        if st[0]=='C' and T.startswith('0010110') and st[2] and all(d%2 for d in st[2]):
            res['XALL%d'%(st[1]%6)]+=1
            if st[1]%6==0: res['XNEST']+=1; res.setdefault('hx',[]).append(('XN',path,st[1],st[2][-10:]))
        try:
            nx=full.fstep(st)
            if st[0]=='C' and st[1]%6==3 and nx[1]%6==0:
                res.setdefault('flips',collections.Counter())[(tuple(nx[2][-8:]),len(nx[2])>8,ftoks(nx[3]),ended)]+=1
            st=nx
        except full.Halt: res['HALT']+=1; res.setdefault('hx',[]).append(path); return
        except Exception as ex: res['EXC']+=1; return
        steps+=1
        pass
    res['steps']+=1
def job(a):
    j,k,L,S=a; res=collections.Counter()
    T=('0'+W(3*k+2))[4:]
    dfs(('Yg',3,[0]*(2*j+1),T),('W',3*k+2),0,False,0,L,S,res,[('W',3*k+2)])
    return a,res
if __name__=='__main__':
    L=int(sys.argv[1]); S=int(sys.argv[2])
    jobs=[(j,k,L,S) for j in range(3) for k in range(2)]
    ALL=collections.Counter()
    with Pool(4) as p:
        for a,res in p.imap_unordered(job,jobs):
            F=res.pop('flips',collections.Counter()); ALL.update(F)
            print(a,{k:v for k,v in res.items() if k not in('ex','hx')},len(F),flush=True)
    import pickle; pickle.dump(ALL,open('flips_%d.pkl'%L,'wb'))
    fr=collections.Counter()
    for (d,lng,tk,e),v in ALL.items(): fr[tk[:2]]+=v
    for k,v in fr.most_common(40): print(v,k)
