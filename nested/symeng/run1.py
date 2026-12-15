import se
from se import *
W=lambda u,c: (L_('00'),R_(u,W6,0),L_('10'*c)) if c else (L_('00'),R_(u,W6,1))
se.setG({'S':[(W(0,1),'S'),(W(0,2),'S'),(W(0,0),'S'),((L_('0010'),),None)]})
nodes,order,edges,fails,nests,left=explore([('C',None,('O',3),(),'S')],maxn=3000)
print(len(order),'nodes',len(fails),'fails',len(nests),'nests','left',left)
if 0:
 for s,r in fails[:15]: print('FAIL',show(s),r)
if 0:
 for s in nests[:30]: print('NEST',show(s))
if __name__=="__main__":
 for i,s in enumerate(order): print(i,show(s),edges.get(i))
