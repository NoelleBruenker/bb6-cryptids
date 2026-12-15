import random,sys,json
sys.path.insert(0,'/home/claude/w/clos')
from macro import cfg
random.seed(int(sys.argv[1])); kinds=sys.argv[3].split(',')
def tok():
    k=random.random()
    if k<0.55: n=random.randint(1,9); return 'W%d'%n,'00'+'10'*n
    if k<0.8: n=random.randint(0,6); return 'X%d'%n,'0010110'+'10'*n
    n=random.randint(0,7); return 'H%d'%n,'0'+'10'*n
meta=open('meta%s.txt'%sys.argv[1],'w')
for _ in range(int(sys.argv[2])):
    r=random.randint(3,30)
    ds=[random.randint(0,7) for _ in range(random.randint(0,8))]
    tk=[tok() for _ in range(random.randint(0,8))]
    T=''.join(b for a,b in tk)
    kind=random.choice(kinds)
    Lr,s,Rr=cfg(kind,r,ds,T)
    print(Lr,s,Rr or '-'); meta.write(json.dumps([kind,r,ds,[a for a,b in tk]])+'\n')
