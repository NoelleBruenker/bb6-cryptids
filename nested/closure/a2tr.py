from full import fstep
W=lambda n:'00'+'10'*n; FILL=W(1)*4
import sys
j,h=1,0; ws=eval(sys.argv[1])
pre='0010110'+'10'*h+''.join(W(n) for n in ws); st=('C',3,[0]*(2*j+1),pre+FILL); n0=len(st[3])
for it in range(40):
    print(it,st[0],st[1],st[2][:10],len(st[2]),'consumed',n0-len(st[3]),st[3][:40]); st=fstep(st)
