import sys,collections,random
from multiprocessing import Pool
from full import fstep, Halt
from s2 import tok
from wcheck import phi_odd, front
def odds(ds): return all(d%2 for d in ds)
def toks(T): return ['X']+tok(T[7:].rstrip('0')+'0') if T.startswith('0010110') else (tok(T.rstrip('0')+'0') if T.strip('0') else [])
def run(args):
    st,N=args; out=collections.Counter(); ex={}
    try:
        for it in range(N):
            if st[0]=='C' and odds(st[2]) and st[1]>=6 and st[1]%6==0:
                tk=toks(st[3]); n=len(st[2])
                key=('nest', 'nd<=1' if n<=1 else 'nd>=2', 'baseonly' if len(tk)<=1 else 'deep', tk[0] if tk else 'E')
                out[key]+=1; ex.setdefault(key,(it,st[1],st[2][:6],tk[:6]))
            st=fstep(st)
    except Halt: out['HALT']+=1
    except Exception as e: out['EXC '+type(e).__name__]+=1
    return out,ex
if __name__=='__main__':
    random.seed(int(sys.argv[1])); jobs=[]
    for _ in range(int(sys.argv[2])):
        ds=[random.choice([1,1,1,3,3,5,7,9]) for _ in range(random.randint(1,40))]
        jobs.append((('P',random.choice([6,9,12,15,18,24,30]),ds,''),int(sys.argv[3])))
    for a in range(1,9):
        for d in (3,5,7):
            for b in (30,70,100): jobs.append((('P',12,[1]*a+[d]+[1]*b,''),int(sys.argv[3])))
    tot=collections.Counter(); exs={}
    with Pool(4) as p:
        for s,e in p.imap_unordered(run,jobs,chunksize=4):
            tot.update(s)
            for k,v in e.items(): exs.setdefault(k,v)
    for k,v in sorted(tot.items(),key=str): print(k,v,exs.get(k,''))
