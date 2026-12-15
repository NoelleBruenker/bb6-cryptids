import sys,random,collections
sys.path.insert(0,'/mnt/project-files/bb6/nested/closure')
exec(open('/tmp/hx2.py').read().split("if __name__")[0])
from multiprocessing import Pool
def gen(rng):
    tk=[]; prev2=True
    for _ in range(rng.randint(1,16)):
        c=rng.random()
        if c<0.15 and prev2 and (not tk or tk[-1][0]=='W'): tk.append(('X',rng.randint(0,6))); prev2=False; continue
        if c<0.25 and tk and tk[-1]==('W',2): tk.append(('H',rng.randint(1,8))); prev2=False; continue
        n=rng.choice([1,1,2,2,2,3,4,5,5,7,8,10,11,13]); tk.append(('W',n)); prev2=(n%3==2)
    return tk
def mk(seed):
    rng=random.Random(seed)
    tk=gen(rng); enc={'W':W,'X':X,'H':H}
    T=''.join(enc[a](b) for a,b in tk)+W(1)
    j=rng.randint(0,4); ks=[rng.choice([0,0,0,1,2,3]) for _ in range(rng.randint(1,12))]
    words=''.join('00'+'10'*(3*k+2) for k in ks)
    return (('Yg',3,[0]*(2*j+1),('0'+words+T)[4:]),int(sys.argv[3])),(j,ks,tk)
def job(seed):
    jb,meta=mk(seed); o=run(jb); return o,meta
if __name__=='__main__':
    s0=int(sys.argv[1]); n=int(sys.argv[2]); tot=collections.Counter(); bad=[]
    with Pool(4) as p:
        for o,meta in p.imap_unordered(job,range(s0,s0+n),chunksize=4):
            tot+=o
            if o.get('HALT') or o.get('W1W') or o.get('EXC'): bad.append((dict(o),meta))
    print(sorted(tot.items())); [print(b) for b in bad[:5]]
