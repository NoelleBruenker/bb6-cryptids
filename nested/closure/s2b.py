from s2 import tok
from full import *
import itertools
st=('P',12,[1]*5+[3],''); nb=0; nd=0
for it in range(1200):
    T=st[3].rstrip('0'); tk=tok(T)
    if any(t[0]=='?' for t in tk) and nb<4: print('BAD',st[0],T[:60],tk[:8]); nb+=1
    for i in range(1,len(tk)-1):
        if tk[i]=='W1' and tk[i+1][0] in 'WX' and nd<4: print('DEEP',st[0],st[2][-6:],tk[:10]); nd+=1; break
    st=fstep(st)
