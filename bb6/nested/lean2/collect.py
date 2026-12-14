import sys, random
sys.path.insert(0,'/home/claude/w')
from tm import *
def cells(t,a,b): return ''.join(str(t.get(i,0)) for i in range(a,b))
def detect(t,p,s,lastmv):
    if lastmv!=1: return None
    b=t.get(p,0)
    if s==5 and b==0 and cells(t,p-5,p)=='01110' and (t.get(p+1,0)==1 or cells(t,p+1,p+5)=='0010' or max(k for k,v in t.items() if v)<p): return 'Y'
    if s==4 and b==1 and cells(t,p-3,p)=='011' and t.get(p+1,0)==0: return 'X'
    if s==3 and b==0 and cells(t,p-4,p)=='0111': return 'Dp'
    if s==1 and b==0 and cells(t,p-2,p)=='01' and cells(t,p-3,p-2)=='0' and all(t.get(p+i,0)==0 for i in range(1,4)): return 'P'
    if s==1 and b==0 and cells(t,p-5,p)=='01111' and all(t.get(p+i,0)==0 for i in range(1,4)): return 'Q'
    return None
pieces={}
def runone(r,ds,maxn):
    t=dict(enumerate(build(r,ds))); p=len(t)-1; s=1; n=0; lastmv=1
    cur=None  # (phase, p0, n0, maxp)
    while n<maxn:
        d=detect(t,p,s,lastmv)
        if d:
            if cur and cur[0] in ('Y','X','Dp'):
                ph,p0,n0,snap0,maxp,leftmost=cur
                # local window: from p0-6 to maxp+2 at start and now
                lo=p0-6; hi=max(maxp,p)+2
                key=(ph, snap0[lo-(p0-6):][:hi-lo], d)
                endw=cells(t,lo,hi)
                pieces.setdefault((ph,d),set()).add((snap0, p-p0, endw[:60], n-n0 if leftmost>p0-40 else 'long'))
            cur=(d,p,n,cells(t,p-6,p+60),p,p)
        b=t.get(p,0); x=T[(s,b)]
        if x is None: return 'HALT'
        w,mv,ns=x; t[p]=w; p+=mv; s=ns; n+=1; lastmv=mv
        if cur: cur=(cur[0],cur[1],cur[2],cur[3],max(cur[4],p),min(cur[5],p))
random.seed(1)
for it in range(40):
    j=random.randint(0,2); ds=[1]+[random.choice([1,1,3,5]) for _ in range(random.randint(1,4))]
    runone(6*j+6,ds,40000)
for k,v in pieces.items(): print(k,len(v))
import pickle; pickle.dump(pieces,open('lean2/pieces.pkl','wb'))
