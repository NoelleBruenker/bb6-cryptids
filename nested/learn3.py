import sys,random,re
from collections import defaultdict,Counter
from ms import macro_run
from counter import counter
def npre(ph,pre):
    m=re.fullmatch(r'(.*?)((?:10)*)',pre)
    # canonical: strip maximal (10)* suffix; record j
    a=pre; j=0
    while a.endswith('10') and len(a)>{'Y':3,'X':2}.get(ph,0): a=a[:-2]; j+=1
    return a,j
def main(seed,N,L,depthcap=400000):
    random.seed(seed)
    T=defaultdict(Counter); EX={}
    LE=defaultdict(Counter)
    for it in range(N):
        r=random.choice([6,12,18,24,30,36]); n=random.randint(1,L)
        ds=[1]+[random.choice([1,1,1,3,5,7]) for _ in range(n-1)]
        res=macro_run(r,ds,depthcap)
        sts=[s for _,s in res if s!='HALT']
        if any(s=='HALT' for _,s in res): print('HALT!!',r,ds)
        for a,b in zip(sts,sts[1:]):
            pa,ra,da,lta,prea,fa=a; pb,rb,db,ltb,preb,fb=b
            A=(pa,lta,npre(pa,prea),fa[:1],'last=%s'%(('e' if da[-1]%2==0 else ('1' if da[-1]==1 else 'o')) if da else '-'), 'stoplast' if da and da[-1]%2==0 else 'stopinner')
            c=counter(ra,list(da))
            if c is None or len(c)!=2:
                LE[(pa,ra%6 if ra>3 else 3, 'first=%s'%(da[:1],))][(pb,)]+=1; continue
            rc,dc=c
            rel=None
            if rb==rc and list(db[:len(dc)])==dc: rel=('app',db[len(dc):])
            elif rb==rc and list(db[:len(dc)-1])==dc[:-1]: rel=('lastchg',dc[-1],db[len(dc)-1:])
            else: rel=('MIS',)
            # generalize suffix wrt j
            B=(pb,ltb,npre(pb,preb),'fuel%+d'%(len(fb)-len(fa)),rel)
            T[A][B]+=1; EX.setdefault((A,B),(r,ds))
    for k in sorted(T,key=str):
        v=T[k]; print(k)
        for kk,c in v.most_common(): print('   ',c,kk,'  ex',EX[(k,kk)])
    print('--- left end events')
    for k in sorted(LE,key=str): print(k,dict(LE[k]))
main(int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]))
