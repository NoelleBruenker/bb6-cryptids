import sys
from msim2 import rule
s=('Dp',3,(0,),('D',),())
for k in range(int(sys.argv[1])):
    p=rule(s)
    if p is None: print('NONE',k,s[0],s[1],s[2][:20],s[3],s[4][:10]); break
    tag,s2=p
    if tag in('N','C9'):
        ph,r,D,e,F=s
        print(k,tag,ph,'r',r,'|D|',len(D),'D',''.join(map(str,D))[:60],e,'|F|',len(F),'F',F[:8],flush=True)
    s=s2
