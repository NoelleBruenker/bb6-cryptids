# show.py TM STEPS [N] : print tape (run-length) at the last N record-breaking moments (either side)
import sys,itertools
def parse(s):
    T={}
    for i,blk in enumerate(s.split('_')):
        for r in range(2):
            c=blk[3*r:3*r+3]
            T[(i,r)]=None if c[2] in '-HZ' else (int(c[0]),1 if c[1]=='R' else -1,ord(c[2])-65)
    return T
def rl(tape,lo,hi,pos,st):
    s=''.join(('[%s]'%'ABCDEF'[st] if i==pos else '')+str(tape.get(i,0)) for i in range(lo,hi+1))
    return s
def comp(s):
    out=[];
    for k,g in itertools.groupby(s): n=len(list(g)); out.append(k if n==1 else f'{k}^{n}' if n<4 else f'({k})^{n}')
    return ''.join(out)
def main():
    tm=sys.argv[1]; N=int(float(sys.argv[2])); K=int(sys.argv[3]) if len(sys.argv)>3 else 30
    T=parse(tm); tape={}; pos=0; st=0; lo=hi=0; hist=[]
    for t in range(N):
        r=tape.get(pos,0); tr=T[(st,r)]
        if tr is None: print('HALT',t); return
        w,m,n=tr; tape[pos]=w; pos+=m; st=n
        if pos<lo or pos>hi:
            lo=min(lo,pos); hi=max(hi,pos)
            hist.append((t,'L' if pos==lo else 'R',lo,hi,pos,st,dict(tape)))
            if len(hist)>K: hist.pop(0)
    for t,side,lo_,hi_,p,s,tp in hist:
        print(t,side,hi_-lo_+1,rl(tp,lo_,hi_,p,s) if hi_-lo_<300 else '...')
main()
