# Aw facing a half-word H_h = 0(10)^h followed by words: where does the gap end? Does it absorb words until a stopper?
import random,collections
import full
from macro import cfg
W=lambda n:'00'+'10'*n
random.seed(3)
R=collections.Counter(); ex={}
for trial in range(4000):
    h=random.randint(0,8); ws=[random.randint(1,9) for _ in range(random.randint(1,6))]
    T='0'+'10'*h+''.join(W(n) for n in ws)+W(1)+'10'*0
    try: nx=full.tm_to_C(cfg('Aw',3,[1,1,2],T),maxs=200000)
    except full.Halt: R['HALT']+=1; continue
    if nx is None: R['none']+=1; continue
    rest=nx[3]
    # how many full words remain intact at the end of the original T?
    k=None
    for i in range(len(ws)+1):
        suf=''.join(W(n) for n in ws[i:])+W(1)
        if T.endswith(rest[-len(suf):]) and rest.endswith(suf) : k=i; break
    key=(h%3, 'ate_all' if k is None or k==len(ws) else 'stopped')
    R[key]+=1
    if key not in ex or len(ex[key])<3: ex.setdefault(key,[]).append((h,ws,rest[:20],k))
print(R)
for k,v in sorted(ex.items(),key=str): print(k,v)
