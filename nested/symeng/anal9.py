import sys,collections
sys.argv=[sys.argv[0],sys.argv[1]]
from run6 import *
print(collections.Counter((s[2][2],s[0]) for s in order))
H=[s for s in order if s[2][2]=='H' and s[0]=='C']
print('H C states',len(H), 'distinct heads',len(set(s[2][1] for s in H)))
print(collections.Counter(len(s[2][1]) for s in H))
print('tails',collections.Counter(s[4] for s in H))
for s in H[-25:]: print(show(s))
