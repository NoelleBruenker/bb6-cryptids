# finite tree check: level start C(3,[0]^(2j+1), X(h)+W_n1+...) reaches len>=4 before reading past prefix
import sys,collections
from multiprocessing import Pool
from full import fstep, Halt
W=lambda n:'00'+'10'*n
FILL=W(1)*4
NS=list(range(1,int(sys.argv[1])+1))+[-(x+1) for x in range(int(sys.argv[2]))]
HM=int(sys.argv[3])
def verdict(j,h,ws):
    pre='0010110'+'10'*h+''.join(W(n) if n>0 else '0010110'+'10'*(-n-1) for n in ws)
    T=pre+FILL; st=('C',3,[0]*(2*j+1),T); n0=len(T); lim=len(pre)
    try:
        prev=0
        for it in range(2000):
            cons=n0-len(st[3])
            if prev+14>lim: return 'need'
            if cons+14>lim and not (it>0 and len(st[2])>=4): return 'need'
            prev=cons
            if st[0]!='C' and it>0 and len(st[2])>=4: return 'ok'
            if st[0]=='C' and len(st[2])>=4: return 'ok'
            if st[0]=='C' and len(st[2])<=2 and it>0: pass
            st=fstep(st)
    except Halt: return 'HALT'
    except Exception as e: return 'EXC '+type(e).__name__
    return 'long'
def solve(args):
    j,h=args; stats=collections.Counter(); bad=[]; stack=[()]; maxd=0
    while stack:
        ws=stack.pop(); v=verdict(j,h,ws)
        if v=='need':
            if len(ws)>=8: stats['depthcap']+=1; bad.append(ws); continue
            for n in NS: stack.append(ws+(n,))
        else:
            stats[v]+=1; maxd=max(maxd,len(ws))
            if v!='ok': bad.append((v,ws))
    return j,h,dict(stats),maxd,bad[:5]
if __name__=='__main__':
    jobs=[(j,h) for j in (0,1) for h in range(0,HM)]
    with Pool(4) as p:
        for r in p.imap_unordered(solve,jobs): print(r,flush=True)
