import sys,collections
sys.argv=[sys.argv[0],sys.argv[1]]
from run6h import *
print(collections.Counter((s[2][2],s[0],s[4]) for s in order).most_common(14))
H=[s for s in order if s[2][2]=='H']
print('heads',collections.Counter(s[2][1] for s in H).most_common(8), len(set(s[2][1] for s in H)))
print('r',collections.Counter(s[1] for s in H).most_common(10), len(set(s[1] for s in H)))
N=[s for s in order if s[2][2] is None]
print('E explicit',len(N),'distinct digit lists',len(set(s[2][1] for s in N)))
print(collections.Counter(len(s[2][1]) for s in N))
for s in N[-10:]: print(show(s))
for s in H[-10:]: print(show(s))
