import pickle,sys
import se
from se import *
W=lambda u,c: (L_('00'),R_(u,W6,0),L_('10'*c)) if c else (L_('00'),R_(u,W6,1))
se.setG({'S':[(W(0,1),'S'),(W(0,2),'S'),(W(0,0),'S'),((L_('0010'),),None)]})
F=pickle.load(open('/mnt/project-files/bb6/nested/closure/fronts2.pkl','rb'))
def unruns(rs): return ''.join('10'*k if t=='A' else ('0'*k if t=='Z' else '1'*k) for t,k in rs)
starts=[('C',None,('O',3),(L_(unruns(f)),),'S') for f in sorted(F)]
nodes,order,edges,fails,nests,left=explore(starts,maxn=int(sys.argv[1]) if len(sys.argv)>1 else 20000)
print(len(order),'nodes',len(fails),'fails',len(nests),'nests','left',left)
import collections
print(collections.Counter(s[2] for s in order))
for s,r in fails[:10]: print('FAIL',show(s),r)
