import sys,random
from collections import Counter
from msim2 import rule
from margin import parks, frame_len, words_to_overflow
random.seed(int(sys.argv[1])); seen=Counter()
for it in range(int(sys.argv[2])):
    kk=random.choice([3,5,10,20,40]); mix=[1]*kk+[random.choice([3,5,7])]
    r=random.choice([6,12,18,24,30]); n=random.randint(2,int(sys.argv[3]))
    s=('Dp',r,tuple([random.choice(mix) for _ in range(n)]),('D',),())
    for k in range(10**6):
        p=rule(s)
        if p is None: break
        ph,r_,D,e,F=s
        if p[0]=='N' and ph!='Dp' and parks(F)==1:
            key=(r_,D)
            if key not in seen:
                t=p[1]; f=frame_len(t[4]); g=words_to_overflow(t)
                print(r_,len(D),'D',D,'j_X',e[1],'frame',f,'g',g,'margin',(g-f) if isinstance(g,int) else g,flush=True)
            seen[key]+=1
        s=p[1]
        if s[0] in('Dp','Q') and not s[4] and s[3] in (('D',),('Q',)) and k>0: break
