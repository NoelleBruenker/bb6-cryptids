import sys; sys.set_int_max_str_digits(0)
import random,sys
sys.setrecursionlimit(100000)
import tower as T2, tower_old as T1
random.seed(1)
def gen(mod,depth=0):
    r=random.random()
    if depth>2 or r<0.3: return random.randint(0,50)
    if r<0.6:
        g=gen(mod,depth+1)
        if mod.sign(g)<0: g=-g
        return mod.pow2(g+ (mod.LIM*4 if depth==0 else 0) + random.randint(0,5))
    a=gen(mod,depth+1); b=gen(mod,depth+1)
    return a+b if random.random()<0.5 else a-b
bad=0
for it in range(3000):
    st=random.getstate(); x1=gen(T1); y1=gen(T1); random.setstate(st); x2=gen(T2); y2=gen(T2)
    ops=[(lambda a,b:a+b),(lambda a,b:a-b),(lambda a,b:a*3+b*5)]
    for op in ops:
        r1=op(x1,y1); r2=op(x2,y2)
        s1=T1.sign(r1); s2=T2.sign(r2)
        d1=r1.desc() if T1.isH(r1) else str(r1); d2=r2.desc() if T2.isH(r2) else str(r2)
        if s1!=s2 or (d1!=d2): 
            bad+=1
            if bad<5: print('BAD',d1[:150],'|',d2[:150])
    if (r1%2)!=(r2%2): bad+=1
print('bad',bad)
