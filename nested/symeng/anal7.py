import sys,collections
sys.argv=[sys.argv[0],sys.argv[1]]
from run6 import *
E=[s for s in order if s[2][0]=='E' and s[0]=='C']
sh=collections.Counter(st_shape(s) for s in E)
print(len(sh),'shapes for',len(E))
print(collections.Counter(len(s[2][1]) for s in E))
vals=collections.Counter()
for s in E:
    for v,c in s[2][1]: vals[v[0]]+=1
print('digit const values',sorted(vals.items())[:30])
print('tails',collections.Counter(s[4] for s in E))
for s in E[-12:]: print(show(s))
import random; random.seed(3)
for s in random.sample(E,12): print(show(s))
