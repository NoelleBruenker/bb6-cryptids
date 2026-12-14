import random, collections, sys
from macro import *
from val import tm_from
random.seed(int(sys.argv[1]))
gaps=collections.Counter(); mism=0; tot=0
for trial in range(int(sys.argv[2])):
    r=random.choice([3,3,3,6,9,12,15])
    ds=[random.choice([0,1,1,1,2,3,5]) for _ in range(random.randint(1,7))]
    st=('P',r,ds,'')
    for it in range(int(sys.argv[3])):
        try: nx=step(st)
        except Gap as g: gaps[str(g)[:40]]+=1; break
        if it<int(sys.argv[4]):
            n=tm_from(cfg(*st),cfg(*nx),300000)
            if n is None or n=='HALT': mism+=1; print('MISMATCH',st[0],nx[0],st[1],st[2][-4:],st[3][:20])
        tot+=1; st=nx
print('steps',tot,'mismatch',mism,'gaps',gaps.most_common(8))
