from macro import *
from val import tm_from
st=('P',3,[1,1,1,1,1],'')
for it in range(90):
    nx=step(st)
    if it>=72: 
        n=tm_from(cfg(*st),cfg(*nx),100000)
        print(it,st[0],st[1],st[2][-7:],repr(st[3][:40]),'->',nx[0],'tm',n)
    st=nx
