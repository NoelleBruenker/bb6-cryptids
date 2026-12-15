import sys
sys.path.insert(0,'/home/claude/w/clos')
import macro4
W=lambda n:'00'+'10'*n
X=lambda j:'0010110'+'10'*j
j=0;t=40
T=X(0)+W(2)*t+X(0)+W(2)+W(1)*4
s=('C',3,[0]*(2*j+1),T)
for it in range(140):
    if it>=20 and it<=140 : print(it,s[0],s[1],s[2],s[3][:30])
    s=macro4.step(s)
