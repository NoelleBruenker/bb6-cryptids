import sys
sys.argv=['x','9','3','7','1']
from a2tree3 import build,FILL
from full import fstep
j,h=0,0; ws=(('X',0),('W',7),('W',8),('W',8),('W',8),('W',9),('W',1),('W',1),('W',1))
pre,xend=build(h,ws); T=pre+FILL; st=('C',3,[0]*(2*j+1),T); n0=len(T)
print('len pre',len(pre),'xend',xend)
for it in range(60):
    print(it,st[0],st[1],len(st[2]),st[2][:8],'cons',n0-len(st[3]),st[3][:30]); st=fstep(st)
