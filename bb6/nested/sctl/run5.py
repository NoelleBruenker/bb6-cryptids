import sys
import sctl
from sctl import *
sctl.TOPFALL=True
K=int(sys.argv[1]); toks=sys.argv[2].split(',')
ln=left_nfa2(); rn=right_nfa2(toks)
for n in (ln,rn):
    n.out['TOP']=[(0,'TOP'),(1,'TOP')]; n.acc.add('TOP')
Ln=full_dfa(ln); Rn=full_dfa(rn)
qL0=frozenset(['B']); qR0=frozenset(['S'])
seen,fails,halts,parent,why=explore(K,Ln,Rn,qL0,qR0)
print(why,len(seen),'fails',len(fails),'halts',len(halts))
tops=sum(1 for c in seen if 'TOP' in c[2] or 'TOP' in c[4]); print('configs with TOP tails',tops)
if halts: print(halts[0])
