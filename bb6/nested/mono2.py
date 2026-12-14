import sys,random
exec(open('mono.py').read().split('random.seed')[0])
random.seed(int(sys.argv[1])); bad=0; tot=0; caps=0
for it in range(int(sys.argv[2])):
    r=random.choice([6,12,18,24,30]); n=random.randint(1,int(sys.argv[3]))
    D=[1]*n
    for _ in range(random.randint(0,2)): D[random.randrange(n)]=random.choice([0,2,3,5])
    D=tuple(D); e=('X',random.choice([0,3])); L=random.randint(0,10)
    base=[2]*L; pos=random.randint(0,L); w=random.choice([5,8,11])
    alt=base[:pos]+[w]+base[pos:]
    g0=g_of(('X',r,D,e,tuple(base))); g1=g_of(('X',r,D,e,tuple(alt)))
    if not isinstance(g0,int) or not isinstance(g1,int): caps+=1; continue
    tot+=1
    if g1 < g0:
        bad+=1
        if bad<15: print('DROP',r,D,e,'L',L,'ins',w,'at',pos,g0,'->',g1,flush=True)
print('tot',tot,'bad',bad,'caps',caps)
