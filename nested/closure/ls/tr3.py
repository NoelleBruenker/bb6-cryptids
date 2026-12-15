import sys
sys.path.insert(0,'/mnt/project-files/bb6/nested/closure')
import full
from ph import fk
W=lambda n:'00'+'10'*n; X=lambda j:'0010110'+'10'*j; H=lambda p:'0'+'10'*p
enc={'W':W,'X':X,'H':H,'END':lambda *a:W(1)}
def go(ds,toks,N=40):
    st=('PC',6,ds,''.join(enc[t[0]](*t[1:]) for t in toks)); c=0
    for i in range(N):
        nx=full.fstep(st)
        if st[0]=='C': c+=1
        print(c if st[0]=='C' else ' ',st[0],st[1],st[2],fk(st[3]) if st[3] else '', st[3][:30])
        if st[0]=='C' and nx[0]=='Yg': print('NEST'); break
        st=nx
go([0,1],[('W',1),('W',1),('W',2),('H',2),('END',)])
print('======')
go([0,0,0,1],[('W',2),('X',0),('W',2),('W',2),('END',)])
