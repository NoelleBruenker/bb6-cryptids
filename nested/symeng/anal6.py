import sys,collections
sys.argv=[sys.argv[0],sys.argv[1]]
from run6 import *
E=[s for s in order if s[2][0]=='E']
print('tags',collections.Counter(s[4] for s in E).most_common(12))
print('nruns',collections.Counter(len(s[2][1]) for s in E))
print('pf',collections.Counter(s[2][2] for s in E))
print('nsegs',collections.Counter(len(s[3]) for s in E))
print('r',collections.Counter(show(('C',s[1],('O',0),(),None)).split()[1] for s in E).most_common(15))
for s in E[-15:]: print(show(s))
