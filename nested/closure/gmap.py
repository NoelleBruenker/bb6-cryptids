from s2 import tok
from macro import step, odds_split
import sys
def first_inner(j, n, maxit=300000):
    st=('C',6*j+6,[1]*n,'0010')
    st=step(st); assert st[0]=='Yg'
    for it in range(maxit):
        st=step(st)
        if st[0]=='C':
            pre,_=odds_split(st[2])
            if not pre and st[1]>=6 and st[1]%6==0:
                T=st[3]
                front='X' if T.startswith('0010110') else tok(T.rstrip('0')+'0')[0]
                ntk=len(tok(T.rstrip('0')+'0')) if front!='X' else -1
                return it, st[1], len(st[2]), sorted(set(st[2])), front, ntk
    return None
for j in range(0,8):
    for n in (8,20,40):
        print(j,n,first_inner(j,n)); sys.stdout.flush()
