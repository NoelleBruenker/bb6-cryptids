import sys,collections
from multiprocessing import Pool
from full import fstep, Halt
W=lambda n:'00'+'10'*n
X=lambda j:'0010110'+'10'*j
FILL=W(1)*4
NW=int(sys.argv[1]); NX=int(sys.argv[2]); HM=int(sys.argv[3]); MAXX=int(sys.argv[4]); CAP=int(sys.argv[5]) if len(sys.argv)>5 else 9
NS=[('W',n) for n in range(1,NW+1)]+[('X',j) for j in range(NX)]
def build(h,ws):
    s='0010110'+'10'*h; xend=0
    for t,n in ws:
        s+= W(n) if t=='W' else (X(n) if t=='X' else ('0'+'10'*n if t=='H' else W(2)*n))
        if t=='X': xend=len(s)
    return s,xend
def verdict(j,h,ws):
    pre,xend=build(h,ws); T=pre+FILL; st=('C',3,[0]*(2*j+1),T); n0=len(T); lim=len(pre); prev=0; minL=99; tiny_after=0
    try:
        for it in range(3000):
            cons=n0-len(st[3])
            if prev+14>lim: return 'need',minL
            if cons+14>lim and not (it>0 and len(st[2])>=4 and cons>=xend+2): return 'need',minL
            prev=cons
            if it>0 and cons>xend+2 and len(st[2])>=4:
                T2=st[3].rstrip('0'); body=T2[7:] if T2.startswith('0010110') else T2
                if '11' in body: return 'S1bad',minL
                return 'ok',minL
            if st[0]=='C' and it>0: minL=min(minL,len(st[2]))
            st=fstep(st)
    except Halt: return 'HALT',minL
    except Exception as e: return 'EXC '+type(e).__name__,minL
    return 'long',minL
def solve(args):
    j,h=args; stats=collections.Counter(); bad=[]; stack=[()]; maxd=0; tinyX=0
    while stack:
        ws=stack.pop(); v,mL=verdict(j,h,ws)
        if v=='need':
            if len(ws)>=CAP: stats['depthcap']+=1; bad.append(ws); continue
            nx=sum(1 for t in ws if t[0]=='X')
            last2=ws[-2:]
            for t in NS+[('R',k) for k in range(3,11)]+[('H',p) for p in range(1,13)]:
                if t[0]=='H' and not (ws and ws[-1]==('W',2)): continue
                if t[0]=='X' and nx>=MAXX: continue
                if t==('W',2) and (last2==(('W',2),('W',2)) or (ws and ws[-1][0]=='R')): continue
                if t[0]=='R' and ws and (ws[-1]==('W',2) or ws[-1][0]=='R'): continue
                stack.append(ws+(t,))
        else:
            stats[v]+=1; maxd=max(maxd,len(ws))
            if any(t[0]=='X' for t in ws) and mL<=2: stats['tiny_with_buriedX']+=1
            if v!='ok': bad.append((v,ws))
    return j,h,dict(stats),maxd,bad[:4]
if __name__=='__main__':
    jobs=[(j,h) for j in (0,1) for h in range(HM)]
    with Pool(4) as p:
        for r in p.imap_unordered(solve,jobs): print(r,flush=True)
