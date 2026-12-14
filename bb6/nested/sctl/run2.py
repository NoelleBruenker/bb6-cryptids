import sys
from sctl import *
K=int(sys.argv[1])
Ln=determinize(digits_left_nfa(),['R']); Rn=determinize(tok_nfa(['0','10','0010110']),['S'])
# start states: left blank-accepting state reachable? use the DFA state containing 'R' that accepts blank: frozenset({'R'})
print('L states',len(Ln.states),'R states',len(Rn.states))
seen,fails,halts,parent,why=explore(K,Ln,Rn,frozenset(['R']),frozenset(['S']))
print(why,len(seen),'fails',[(a,sorted(map(str,b)) if isinstance(b,frozenset) else b,c,n) for (a,b,c),n in fails.most_common(6)],'halts',len(halts))
