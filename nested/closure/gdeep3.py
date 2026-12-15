import collections,re,sys,time,random,pickle
from multiprocessing import Pool
from s2 import tok
from macro import step
def tc(t):
    if t=='X': return 'X'
    if t[0]=='?': return '?'
    n=int(t[1:]); return t[0]+('1' if n%3==1 else '2' if n%3==2 else '0')
I=r'(?:(?:W2)*W1)*E'
G=re.compile(r'^(?:X'+I+r'|W1'+I+r'|W2E|W2H.'+I+r'|W0(?:W1E|W2'+I+r'))$')
def classes(T):
    if T.startswith('0010110'):
        mm=re.match(r'0010110((?:10)*)',T); tk=['X']+(tok(T[mm.end():].rstrip('0')+'0') if T[mm.end():].strip('0') else [])
    else: tk=tok(T.rstrip('0')+'0')
    return [tc(t) for t in tk]
def job(args):
    r,ds,N=args
    st=('P',r,ds,''); bad=collections.Counter(); ex={}; good=0; maxr=0; nests=0
    t0=time.time()
    for it in range(N):
        if time.time()-t0>200: break
        if st[0]=='C':
            s=''.join(classes(st[3]))+'E'
            if G.match(s): good+=1
            else:
                k=s[:6]; bad[k]+=1
                if k not in ex: ex[k]=(s[:80],st[1],''.join(map(str,st[2]))[-20:])
        maxr=max(maxr,st[1])
        st2=step(st)
        if st2 is None: return (args[:2],'NONE',good,dict(bad),ex,maxr)
        st=st2
    return (args[:2],it,good,dict(bad),ex,maxr)
if __name__=='__main__':
    random.seed(int(sys.argv[1]))
    jobs=[]
    for _ in range(int(sys.argv[2])):
        r=random.choice([6,12,18,24])
        pre=[random.choice([1,1,1,3,5,0,2]) for _ in range(random.randint(0,5))]
        jobs.append((r,pre+[1]*random.randint(5,60),20000))
    with Pool(4) as p: res=p.map(job,jobs)
    tot=collections.Counter(); exs={}; G_=0
    for a,it,good,bad,ex,maxr in res:
        G_+=good; tot.update(bad)
        for k,v in ex.items(): exs.setdefault(k,(a,v))
        print(a[0],len(a[1]),it,'good',good,'bad',sum(bad.values()),'maxr',maxr,flush=True)
    print('TOTAL good',G_,'bad',sum(tot.values()))
    for k,v in tot.most_common(): print(k,v,exs[k])
    pickle.dump(res,open('gdeep3_%s.pkl'%sys.argv[1],'wb'))
