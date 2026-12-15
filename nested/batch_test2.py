import random,sys
import msim2
from symmac import rule as srule, batch, normF
from symmac_test import tosym, fromsym
random.seed(int(sys.argv[1])); bad=0; used={}
def canon(s): return (s[0],s[1],tuple(s[2]),s[3],tuple(s[4]))
import time
for it in range(int(sys.argv[2])):
    t0=time.time()
    r=random.choice([3,6,9,12,18])
    s=('X',r,tuple(random.choice([1,1,1,1,3]) for _ in range(random.randint(1,6))),('X',random.choice([0,3])),tuple(random.choice([2]*8+[5,1]) for _ in range(random.randint(0,60)))+(1,)+tuple([2]*random.randint(0,30)))
    if random.random()<.3: s=('Dp',r,tuple(random.choice([1,1,1,3]) for _ in range(random.randint(0,6))),('D',),())
    ss=tosym(s); plain=s; n=0; ok=True
    for k in range(60):
        if time.time()-t0>5: print("SLOW",it,fromsym(ss)[:3],flush=True); break
        try: b=batch(ss)
        except TimeoutError: break
        if b:
            tag,ns,u=b; used[tag]=used.get(tag,0)+1
            if u>3000: break
            for _ in range(u):
                p=msim2.rule(plain)
                if p is None: ok=False; break
                plain=p[1]
            ss=ns
        else:
            q=srule(ss); p=msim2.rule(plain)
            if (q is None)!=(p is None): ok=False
            if q is None or p is None: break
            ss=q[1]; plain=p[1]
        if not ok or canon(fromsym(ss))!=canon(plain):
            bad+=1; print('MISMATCH after',b and b[0],'\n',fromsym(ss)[:4],'\n',plain[:4]); break
print('bad',bad,used)
