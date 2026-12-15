import sys
from msim2 import rule
r=int(sys.argv[1]); D0=eval(sys.argv[2])
s=('Dp',r,tuple(D0),('D',),())
for k in range(int(sys.argv[3])):
    p=rule(s)
    if p is None: print('NONE',k,s[:3],s[3],s[4][:8]); break
    tag,s2=p
    if tag in('N','C9') or (s[0]=='Y' and tag in ('N','C9')): print(k,tag,'from',s[0],'r',s[1],'|D|',len(s[2]),s[3],'F',s[4][:6],'|F|',len(s[4]),flush=True)
    s=s2
