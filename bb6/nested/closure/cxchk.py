from s2 import tok
from macro import step, odds_split
def run(st,maxit=300000):
    nests=[]
    for it in range(maxit):
        st=step(st)
        if st[0]=='C':
            pre,_=odds_split(st[2])
            if not pre and st[1]>=6 and st[1]%6==0:
                T=st[3]; isX=T.startswith('0010110')
                ntok=-1 if isX else len(tok(T.rstrip('0')+'0'))
                f='X' if isX else tok(T.rstrip('0')+'0')[0]
                nests.append((it,st[1],len(st[2]),f,ntok))
                if len(nests)>=4: break
    return nests
print(run(('C',12,[1,1,1,1,3]+[1]*70,'0010')))
