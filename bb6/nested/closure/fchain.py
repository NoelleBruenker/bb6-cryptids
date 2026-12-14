from s2 import tok
from macro import step, odds_split
def first_inner(j, ks, maxit=200000):
    st=('C',6*j+6,[2*k+1 for k in ks],'0010')
    st=step(st); assert st[0]=='Yg'
    for it in range(maxit):
        st=step(st)
        if st[0]=='C':
            pre,_=odds_split(st[2])
            if not pre:
                T=st[3]
                inner = not T.startswith('0010110') and len(tok(T.rstrip('0')+'0'))>1 or T.startswith('0010110')
                if st[1]>=6 and st[1]%6==0:
                    front='X' if T.startswith('0010110') else tok(T.rstrip('0')+'0')[0]
                    return it, st[1], len(st[2]), set(st[2]), front, inner
    return None
for j in range(0,7):
    for ks in ([0],[1],[0,0],[1,0],[2,1],[0,0,0],[1,1,1],[2,0,1,0]):
        print(j,ks,first_inner(j,ks))
