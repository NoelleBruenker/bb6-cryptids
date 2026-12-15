import collections,re,sys,time,random,pickle
from multiprocessing import Pool
exec(open('gdeep3.py').read().split("def job")[0])
from macro import step
Gp=re.compile(r'^(?:X|W0|W1|W2|W2H.)'+I+'$')
def phi_odd(ds):
    for x in reversed(ds):
        if x!=1: return x==0
    return False
def job(args):
    r,ds,N=args
    st=('P',r,ds,''); g=gp=0; badG=collections.Counter(); badGp=collections.Counter(); ex={}; Wbad=0; Wex=None; xf=0
    t0=time.time(); maxw1=0
    for it in range(N):
        if time.time()-t0>240: break
        if st[0]=='C':
            cl=classes(st[3]); s=''.join(cl)+'E'
            maxw1=max(maxw1,cl.count('W1'))
            if G.match(s): g+=1
            else:
                badG[s[:6]]+=1
                if Gp.match(s): gp+=1
                else:
                    badGp[s[:8]]+=1; ex.setdefault(s[:8],(s[:60],st[1],st[2][-12:]))
            if cl and cl[0]=='X':
                xf+=1
                if not phi_odd(st[2]):
                    Wbad+=1; Wex=Wex or (s[:60],st[1],st[2][-12:])
        st2=step(st)
        if st2 is None: return (args[:2],'NONE',g,gp,dict(badG),dict(badGp),ex,Wbad,Wex,xf,maxw1)
        st=st2
    return (args[:2],it,g,gp,dict(badG),dict(badGp),ex,Wbad,Wex,xf,maxw1)
if __name__=='__main__':
    random.seed(int(sys.argv[1])); jobs=[]
    for _ in range(int(sys.argv[2])):
        r=random.choice([6,12,18,24])
        pre=[random.choice([1,1,3,5,7,0,2]) for _ in range(random.randint(1,6))]
        mid=[random.choice([1,3,5])]+[1]*random.randint(0,4)
        jobs.append((r,pre+mid+[1]*random.randint(20,90),15000))
    with Pool(4) as p:
        for a,it,g,gp,bG,bGp,ex,Wb,Wex,xf,mw in p.imap_unordered(job,jobs):
            print(a[0],a[1][:12],len(a[1]),it,'G',g,'G-only-viol',gp,'Gp-viol',sum(bGp.values()),'Xfronts',xf,'Wbad',Wb,'maxW1',mw,ex if ex else '',Wex or '',flush=True)
