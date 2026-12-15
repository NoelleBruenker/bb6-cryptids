import sys,collections,random,itertools
from multiprocessing import Pool
from full import fstep, Halt
from nestlog import toks
from wcheck import phi_odd
def cls(t):
    if t=='X': return 'X'
    n=int(t[1:]); return t[0]+str(n%3)
def run(args):
    st,N=args; out=collections.Counter(); ex={}
    try:
        for it in range(N):
            if st[0]=='C':
                tk=toks(st[3]); c=[cls(t) for t in tk]
                if c and c[0]=='X' and not phi_odd(st[2]): out['W_BAD']+=1; ex.setdefault('W_BAD',(args[0],it))
                if len(c)>=3 and c[0]=='W0' and c[1]=='W1': out['DANGER']+=1; ex.setdefault('DANGER',(args[0],it,c[:8]))
                if len(c)>=2 and c[0]=='W0' and c[1]=='W1' and len(c)==2: out['W0W1base']+=1
                if c and c[0]=='X' and all(d%2 for d in st[2]) and st[1]%6==0: out['XNEST']+=1; ex.setdefault('XNEST',(args[0],it))
            st=fstep(st)
    except Halt as h: out['HALT']+=1; ex['HALT']=(args[0],str(h)[:80])
    except Exception as e: out['EXC '+type(e).__name__]+=1
    return out,ex
if __name__=='__main__':
    jobs=[]
    for r in (6,9,12,15,18,24,30,36):
        for n in range(1,4):
            for ds in itertools.product([0,1,2,3,5,7,9,11],repeat=n):
                jobs.append((('P',r,list(ds),''),3000))
                jobs.append((('C',r,list(ds),'0010'),3000))
    print(len(jobs),flush=True)
    tot=collections.Counter(); exs={}
    with Pool(4) as p:
        for s,e in p.imap_unordered(run,jobs,chunksize=16):
            tot.update(s)
            for k,v in e.items(): exs.setdefault(k,v)
    for k,v in sorted(tot.items(),key=str): print(k,v,exs.get(k,''))
