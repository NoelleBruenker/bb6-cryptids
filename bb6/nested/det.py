import sys
from tm import *
def cells(t,p,a,b): return ''.join(str(t.get(i,0)) for i in range(p+a,p+b))
def detect(m,lastmv):
    t,p,s=m.t,m.p,m.s; b=t.get(p,0)
    if lastmv!=1: return None
    L5=cells(t,p,-5,0); R3=cells(t,p,0,3)
    if s==5 and b==0 and L5=='01110' and (t.get(p+1,0)==1 or cells(t,p,1,5)=='0010' or max(k for k,v in t.items() if v)<p): return 'Y'
    if s==4 and b==1 and cells(t,p,-3,0)=='011' and t.get(p+1,0)==0: return 'X'
    if s==3 and b==0 and cells(t,p,-4,0)=='0111': return 'Dp'
    if s==1 and b==0 and cells(t,p,-2,0)=='01' and cells(t,p,-3,-2)=='0' and all(t.get(p+i,0)==0 for i in range(1,4)): return 'P'
    if s==1 and b==0 and cells(t,p,-5,0)=='01111' and all(t.get(p+i,0)==0 for i in range(1,4)): return 'Q'
    return None
if __name__=='__main__':
    r=int(sys.argv[1]); ds=list(map(int,sys.argv[2].split(','))); maxn=int(sys.argv[3]) if len(sys.argv)>3 else 10**6
    t=build(r,ds); m=TM(t,len(t),1); lastmv=1
    from tok import snap
    while m.n<maxn:
        d=detect(m,lastmv)
        if d: print(m.n,d,snap(m)[:200])
        b=m.t.get(m.p,0); x=T[(m.s,b)]
        if x is None: print('HALT'); break
        w,mv,ns=x; m.t[m.p]=w; m.p+=mv; m.s=ns; m.n+=1; lastmv=mv
