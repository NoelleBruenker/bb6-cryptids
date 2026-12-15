import random,sys
from far import *
random.seed(1); found=0; bad=0
def sim(TM,steps):
    tape={}; p=0; s=0
    for i in range(steps):
        t=TM[(s,tape.get(p,0))]
        if t is None: return i
        tape[p]=t[0]; p+=1 if t[1]=='R' else -1; s=t[2]
    return None
for _ in range(400):
    S=3
    tr=[]
    for s in range(S):
        for b in (0,1):
            if random.random()<0.12: tr.append('---')
            else: tr.append(str(random.randint(0,1))+random.choice('LR')+'ABC'[random.randint(0,S-1)])
    m='_'.join(tr[2*s]+tr[2*s+1] for s in range(S))
    TM,_=parse(m)
    if '---' not in m: continue
    ok=None
    for side,tm in (('L',TM),('R',mirror(TM))):
        for n in range(1,4):
            for D in dfas(n):
                if check(tm,S,D): ok=(side,n,D); break
            if ok: break
        if ok: break
    if ok:
        found+=1
        h=sim(TM,200000)
        if h is not None: bad+=1; print('UNSOUND',m,ok,h)
print('found',found,'bad',bad)
