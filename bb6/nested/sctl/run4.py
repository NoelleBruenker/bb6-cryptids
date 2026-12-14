import sys
from sctl import *
K=int(sys.argv[1]); toks=sys.argv[2].split(',')
Ln=full_dfa(left_nfa2()); Rn=full_dfa(right_nfa2(toks))
qL0=[q for q in Ln.St if q==frozenset(['B'])] or [q for q in Ln.St if 'B' in q]
qR0=frozenset(['S'])
print('L',len(Ln.St),'R',len(Rn.St), qL0[:1])
seen,fails,halts,parent,why=explore(K,Ln,Rn,qL0[0],qR0)
print(why,len(seen),'fails',[(a,sorted(map(str,b)),c,n) for (a,b,c),n in fails.most_common(6)],'halts',len(halts))
if halts: print(halts[0])
