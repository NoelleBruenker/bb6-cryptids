import random,sys
sys.path.insert(0,'/home/claude/w/clos')
from macro import cfg
random.seed(int(sys.argv[1]))
def tok():
    k=random.random()
    if k<0.5: return '00'+'10'*random.randint(1,9)
    if k<0.7: return '0010110'+'10'*random.randint(0,6)
    if k<0.9: return '0'+'10'*random.randint(0,7)
    return random.choice(['1','11','0','00','011','0111'])
for _ in range(int(sys.argv[2])):
    r=random.randint(3,30)
    ds=[random.randint(0,7) for _ in range(random.randint(0,8))]
    T=''.join(tok() for _ in range(random.randint(0,8)))
    kind=random.choice(['C','PC','Aw','Dp','Yg','Xw'])
    Lr,s,Rr=cfg(kind,r,ds,T)
    print(Lr,s,Rr or '-')
