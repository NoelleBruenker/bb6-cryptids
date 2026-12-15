import sys,collections
import se
from se import *
W=lambda u,c: (L_('00'),R_(u,W6,0),L_('10'*c)) if c else (L_('00'),R_(u,W6,1))
se.setG({'S':[(W(0,1),'S'),(W(0,2),'S'),(W(0,0),'S'),((L_('0010'),),None)]})
se.WINDOWS=True; se.HKEEP=1; se.COARSE=True; se.KEEPK=False; se.WINH=True
start=('Yg',(3,()),('E',(((0,()),(5,())),),None,0),(L_('0100010100010100010100010100010100010'),),None)
nodes,order,edges,fails,nests,left=explore2([start],maxn=int(sys.argv[1]) if len(sys.argv)>1 else 20000)
print(len(order),'nodes',len(fails),'fails',len(nests),'nests','left',left)
print(collections.Counter((s[0],s[2][0]) for s in order))
fc=collections.Counter(r[1] if len(r)>1 else r for s,r in fails); print(fc)
for s,r in fails[:12]: print('FAIL',show(s),r)
if len(sys.argv)>2:
    for i,s in enumerate(order): print(i,show(s),edges.get(i))
print('tags',len(se.NEST_TAGS))
