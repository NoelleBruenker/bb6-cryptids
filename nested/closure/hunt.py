import random, sys, collections
from macro import *
from inv import inv
random.seed(int(sys.argv[1])); found=collections.Counter(); steps=0
for trial in range(int(sys.argv[2])):
    r=random.choice([3,6,6,6,12,12,9,15,18])
    ds=[random.choice([0,1,1,1,1,1,3,2]) for _ in range(random.randint(1,5))]
    st=('P',r,ds,'')
    for it in range(int(sys.argv[3])):
        if not inv(st):
            found[(st[0],st[3][:20])]+=1
            if sum(found.values())<4: print('NONINV after',it,'from',r,ds,':',st[0],st[1],st[2][-6:],st[3][:40])
            break
        try: st=step(st)
        except Gap as g: found['GAP '+str(g)[:30]]+=1; break
        steps+=1
print(steps, found.most_common(10))
