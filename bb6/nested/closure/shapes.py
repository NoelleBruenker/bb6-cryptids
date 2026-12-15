import random, collections, sys, re
from macro import *
def tok(T):
    out=[];i=0
    while i<len(T):
        m=re.match(r'00((?:10)+)',T[i:])
        if m:
            n=len(m.group(1))//2; out.append('W'); i+=m.end(); continue
        out.append(T[i]); i+=1
    s=''.join(out)
    s=re.sub(r'W{2,}','W*',s)
    return s
random.seed(5)
sh=collections.defaultdict(collections.Counter)
for trial in range(80):
    r=random.choice([3,3,3,6,9,12,15])
    ds=[random.choice([0,1,1,1,2,3,5]) for _ in range(random.randint(1,7))]
    st=('P',r,ds,'')
    for it in range(3000):
        nx=step(st); sh[st[0]][tok(st[3])]+=1; st=nx
for k,c in sh.items(): print(k, c.most_common(12))
