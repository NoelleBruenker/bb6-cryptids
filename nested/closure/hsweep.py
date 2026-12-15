# Aw facing H_h then words: how many tokens does the gap read, as a function of the residues of the word sizes?
import itertools,collections,re
import gaploc,full
from macro import cfg
W=lambda n:'00'+'10'*n
R=collections.defaultdict(set)
for h in range(0,7):
  for k in (1,2,3,4):
    for ws in itertools.product(range(1,8),repeat=k):
        T='0'+'10'*h+''.join(W(n) for n in ws)+W(1)
        gaploc.STAT.clear(); nx=gaploc.tm_to_C(cfg('Aw',3,[1,1,2],T),maxs=100000)
        v=list(gaploc.STAT.values())[0]; hi=v[2]
        ends=[1+2*h]; 
        for n in ws: ends.append(ends[-1]+2+2*n)
        ktok=next((i for i,e in enumerate(ends) if hi<=e+6),'end')
        # signature: residues of words up to the one where it stops
        R[(h%3 if h>0 else 'h0', ktok if ktok!='end' else 'end')].add(tuple(min(n,4) if n<4 else 3+(n%3) for n in ws[:ktok if ktok!='end' else k]))
for key in sorted(R,key=str):
    sigs=R[key]; last=collections.Counter(s[-1] if s else None for s in sigs); inner=collections.Counter(x for s in sigs for x in s[:-1])
    print(key,len(sigs),'last word class',dict(last),'inner classes',dict(inner))
