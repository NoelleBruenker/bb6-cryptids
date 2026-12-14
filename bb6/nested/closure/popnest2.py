from popnest import level
import random, collections, sys
random.seed(3); tab=collections.Counter(); ex={}
for trial in range(400):
    j=random.randrange(0,4); n=random.randrange(1,22)
    ks=[random.choice([0,0,0,0,1,2,3]) for _ in range(n)]
    res=level(j,ks,20000)
    if res[0]=='NEST-before-pop':
        it,r,nd,front=res[2][0]
        key=('nest',j,r,nd,front[0]+str(int(front[1:])%3) if front!='X' else 'X')
    else: key=(res[0],j)
    tab[key]+=1; ex.setdefault(key,(ks,res))
for k,v in sorted(tab.items(),key=str): print(v,k,ex[k][0][:14])
