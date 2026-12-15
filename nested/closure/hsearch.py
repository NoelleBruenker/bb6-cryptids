import random, sys, collections
from full import *
def rwm(): return '00'+'101010'*random.randint(0,2)+'1010'
def rf(): return '00'+'101010'*random.randint(0,2)+'10'
def rx(): return '0010110'+'101010'*random.randint(0,2)
def rT():
    s=''
    for _ in range(random.randint(0,4)): s+=random.choice([rwm,rwm,rf,rx])()
    return s+random.choice(['0010','001010'])
c11=collections.Counter(); random.seed(int(sys.argv[1])); halts=0; tot=0
for trial in range(int(sys.argv[2])):
    kind=random.choice(['Yg','C','Xw'])
    r=random.choice([3,6,6,12,9,18])
    ds=[random.choice([1,1,3,0,2,5]) for _ in range(random.randint(1,3))]
    T=rT()
    if kind=='Yg': T='010'+'101010'*random.randint(0,2)+T
    if kind=='Xw': T='10'+'101010'*random.randint(0,2)+T
    st=(kind,r,ds,T)
    try:
        for it in range(int(sys.argv[3])):
            st=fstep(st); tot+=1
            if st[0]=='C' and st[3].startswith('0011'):
                c11[(st[1]%6, all(d%2 for d in st[2]))]+=1
            if len(st[3])>4000 or len(st[2])>3000: break
    except Halt as h:
        halts+=1; print('HALT from',(kind,r,ds,T),'after',it,'macro steps; last',st[0],st[1],st[2][-5:],st[3][:30]); 
    except Gap as g: pass
print('C0011',c11); print('tot',tot,'halts',halts,'fallbacks',FB.most_common(8))
