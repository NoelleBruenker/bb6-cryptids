import random,sys
sys.path.insert(0,'/home/claude/w/clos')
from macro import cfg
random.seed(int(sys.argv[1]))
def word(n): return '00'+'10'*n
out=[]
for _ in range(int(sys.argv[2])):
    j=random.randint(0,3); r=6*j+6
    ds=[random.choice([1,1,1,3,5]) for _ in range(random.randint(1,6))]
    xj=random.randint(0,6)
    T='0010110'+'10'*xj+''.join(word(random.choice([1,2,2,2,4,5,7,8])) for _ in range(random.randint(0,5)))+'0010'
    Lr,s,Rr=cfg('C',r,ds,T)
    print(Lr,s,Rr or '-')
