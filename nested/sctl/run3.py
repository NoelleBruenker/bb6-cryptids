import sys
from sctl import *
K=int(sys.argv[1]); toks=sys.argv[2].split(',')
Ln=full_dfa(digits_left_nfa()); Rn=full_dfa(tok_nfa(toks))
qL0=frozenset(['R']); qR0=frozenset(['S'])
print('L',len(Ln.St),'R',len(Rn.St))
seen,fails,halts,parent,why=explore(K,Ln,Rn,qL0,qR0)
print(why,len(seen),'fails',[(a,sorted(map(str,b)),c,n) for (a,b,c),n in fails.most_common(6)],'halts',len(halts))
if halts: print(halts[0])
