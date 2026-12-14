import sys,random
from collections import Counter
from val3 import tmseq, check
random.seed(int(sys.argv[1])); C=Counter(); EX={}
for it in range(int(sys.argv[2])):
    r=random.choice([3,6,9,12,15,18])
    D=[random.choice([1,1,1,3,5,0,2]) for _ in range(random.randint(0,4))]
    F=[]
    for f in range(random.randint(1,3)):
        F+= [random.choice([2,2,2,5,8]) for _ in range(random.choice([0,0,1,3,10,40]))]+[random.choice([1,1,4,7])]
    F[-1]=1
    ph,pre=random.choice([('X','10'),('X','1010101010'),('Y','010'),('Y','0'),('Dp','')])
    if ph=='Dp' and random.random()<0.5: F=[]
    check(tmseq(tape_args=(r,D,ph,pre,F),N=int(sys.argv[3])),C,EX)
print(dict(C))
for k,v in EX.items(): print(k,str(v)[:500])
