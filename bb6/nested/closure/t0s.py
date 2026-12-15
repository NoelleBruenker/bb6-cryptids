import collections,random
from full import fstep
from nestlog import toks
random.seed(2); C=collections.Counter(); ex={}
for _ in range(60):
    ds=[random.choice([1,1,1,3,3,5,7,9]) for _ in range(random.randint(1,40))]
    st=('P',random.choice([6,9,12,15,18,24,30]),ds,'')
    try:
        for it in range(4000):
            if st[0]=='Yg' and st[1]==3 and all(d==0 for d in st[2]) and len(st[2])%2==1 and len(st[2])<=3:
                k=(len(st[2]),st[3][:3]); C[k]+=1; ex.setdefault(k,st[3][:60])
            st=fstep(st)
    except Exception: pass
for k,v in C.items(): print(k,v,ex[k])
