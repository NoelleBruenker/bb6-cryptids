# macro-state extraction at exact sweep starts
import sys,re
from tm import *
from det import detect
WRE=re.compile(r'00((?:10)+)(?=0|$)')
def left_parse(s):
    # s = cells from first 1 up to (excluding) head; returns r, digits, leftover tail string
    m=re.match(r'1+',s); r=m.end(); i=r; ds=[]
    while True:
        m=re.compile(r'0(1+)(?=0)').match(s,i)
        if not m:
            break
        L=len(m.group(1))
        if L%3!=2: break
        ds.append((L-2)//3); i=m.end()
    return r,ds,s[i:]
def parse_words(s):
    i=0; out=[]
    while i<len(s):
        if s[i:].strip('0')=='' : return out
        m=WRE.match(s,i)
        if not m: return None
        out.append(len(m.group(1))//2); i=m.end()
    return out
def right_parse(s):
    for k in range(0,400):
        w=parse_words(s[k:])
        if w is not None: return s[:k],w
    s=s.rstrip('0')
    out=[]; i=0
    # leading partial: anything until first '00'
    j=s.find('00')
    if j<0: return s,[]
    pre=s[:j]; i=j
    while i<len(s):
        m=WRE.match(s,i)
        if m: out.append(len(m.group(1))//2); i=m.end(); continue
        out.append('?'+s[i:]); break
    return pre,out
def mstate(m,ph):
    ks=[k for k,v in m.t.items() if v]; lo=min(ks); hi=max(ks)
    L=''.join(str(m.t.get(i,0)) for i in range(lo,m.p))
    R=''.join(str(m.t.get(i,0)) for i in range(m.p,hi+4))
    r,ds,lt=left_parse(L); pre,ws=right_parse(R)
    return (ph,r,tuple(ds),lt,pre,tuple(ws))
def macro_run(r,ds,maxn=10**7,tape=None,cb=None):
    if tape is None:
        t=build(r,ds); m=TM(t,len(t),1)
    else: m=tape
    lastmv=1; out=[]
    while m.n<maxn:
        d=detect(m,lastmv)
        if d:
            st=mstate(m,d)
            if cb: cb(m.n,st)
            else: out.append((m.n,st))
        b=m.t.get(m.p,0); x=T[(m.s,b)]
        if x is None: out.append((m.n,'HALT')); break
        w,mv,ns=x; m.t[m.p]=w; m.p+=mv; m.s=ns; m.n+=1; lastmv=mv
    return out
if __name__=='__main__':
    r=int(sys.argv[1]); ds=list(map(int,sys.argv[2].split(','))); mx=int(sys.argv[3])
    for n,st in macro_run(r,ds,mx): print(n,st)
