import sys,collections
from multiprocessing import Pool
from full import fstep, Halt
W=lambda n:'00'+'10'*n
X=lambda j:'0010110'+'10'*j
FILL=W(1)*4
NS=[('W',n) for n in range(1,10) if n!=2]+[('W',2)]+[('X',j) for j in range(3)]
def build(ws): return W(3)+''.join(W(n) if t=='W' else (X(n) if t=='X' else W(2)*n) for t,n in ws)
def verdict(m,ws,r):
    pre=build(ws); T=pre+FILL; st=('C',r,[m,0],T); n0=len(T); lim=len(pre); prev=0; xend=0
    s=W(3)
    for t,n in ws:
        s+=W(n) if t=='W' else (X(n) if t=='X' else W(2)*n)
        if t=='X': xend=len(s)
    try:
        for it in range(3000):
            cons=n0-len(st[3])
            if prev+14>lim: return 'need'
            if cons+14>lim and not (it>0 and len(st[2])>=4 and cons>xend+2): return 'need'
            prev=cons
            if it>0 and cons>xend+2 and len(st[2])>=4: return 'ok'
            st=fstep(st)
    except Halt: return 'HALT'
    except Exception as e: return 'EXC '+type(e).__name__
    return 'long'
def solve(a):
    m,r=a; S=collections.Counter(); stack=[()]; bad=[]; md=0
    while stack:
        ws=stack.pop(); v=verdict(m,ws,r)
        if v=='need':
            if len(ws)>=10: S['cap']+=1; bad.append(ws); continue
            nx=sum(t[0]=='X' for t in ws)
            for t in NS+[('R',k) for k in (3,4,5,6,9,10)]:
                if t[0]=='X' and nx>=1: continue
                if t==('W',2) and (ws[-2:]==(('W',2),('W',2)) or (ws and ws[-1][0]=='R')): continue
                if t[0]=='R' and ws and (ws[-1]==('W',2) or ws[-1][0]=='R'): continue
                stack.append(ws+(t,))
        else:
            S[v]+=1; md=max(md,len(ws))
            if v!='ok': bad.append((v,ws))
    return m,r,dict(S),md,bad[:3]
if __name__=='__main__':
    jobs=[(m,r) for m in (0,1,2,3,4,5,8,13,30) for r in (3,9)]
    with Pool(4) as p:
        for x in p.imap_unordered(solve,jobs): print(x,flush=True)
