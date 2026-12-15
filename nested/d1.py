import sys,random
from collections import Counter
from msim2 import rule
from margin import words_to_overflow, frame_len
random.seed(int(sys.argv[1])); seen={}
for it in range(int(sys.argv[2])):
    j=random.choice([0,1,2,3]); p5=random.choice([0,0.02,0.05,0.1,0.3])
    F=tuple(5 if random.random()<p5 else (8 if random.random()<p5/3 else 2) for _ in range(400))+(1,)
    s=('Y',3,(0,)*(2*j+1),('j',0),F)
    for k in range(20000):
        p=rule(s)
        if p is None: break
        ph,r,D,e,F_=s
        if p[0]=='N' and ph=='X':
            key=(r,D,e)
            if key not in seen:
                t=p[1]; f=frame_len(t[4]); g=words_to_overflow(t)
                seen[key]=(f,g)
        s=p[1]
        if s[0] in('Dp','Q') and not s[4]: break
rows=sorted(seen.items(),key=lambda kv:(kv[0][0],len(kv[0][1])))
for (r,D,e),(f,g) in rows:
    print(r,len(D),e,'D',''.join(str(d) if d<10 else '+' for d in D)[:80],'f',f,'g',g,'margin',(g-f) if isinstance(g,int) else g)
