import collections,random,re
import full
from macro import step,Gap,cfg
random.seed(13); R=collections.Counter(); bad=collections.Counter(); ex={}
for _ in range(100):
    ds=[random.choice([1,1,1,3,3,5,7,9]) for _ in range(random.randint(1,40))]
    st=('P',random.choice([6,9,12,15,18,24,30]),ds,'')
    try:
        for it in range(5000):
            if st[0]=='C':
                T=st[3]; body=T[7:] if T.startswith('0010110') else T
                if '11' in body: bad['S1viol']+=1; ex.setdefault('S1',T[:30])
            try: nx=step(st)
            except Gap as g:
                R[(st[0],str(g)[:9])]+=1; nx=full.tm_to_C(cfg(*st))
            st=nx
    except Exception as e: R['exc '+type(e).__name__]+=1
print(R); print(bad, ex)
