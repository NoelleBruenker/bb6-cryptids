import random, sys, collections
from macro import *
random.seed(int(sys.argv[1])); cnt=collections.Counter(); ex=[]
for trial in range(int(sys.argv[2])):
    r=random.choice([3,6,6,12,9,15,18]); ds=[random.choice([0,1,1,1,1,3,2]) for _ in range(random.randint(1,6))]
    st=('P',r,ds,'')
    for it in range(int(sys.argv[3])):
        k=st[0]; T=st[3]
        if k in ('Yg',) and T.startswith('011'): cnt['Y011']+=1; ex.append((r,ds,it)); 
        if k=='C' and T.startswith('0010110') : cnt['C_X']+=1
        try: st=step(st)
        except Gap as g: cnt['GAP '+str(g)[:25]]+=1; break
print(cnt.most_common()); print(ex[:5])
