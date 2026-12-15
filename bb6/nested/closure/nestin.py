import sys,collections
sys.argv=['x','9','3','7','1','14']
import a2tree5 as a, full
orig=full.fstep; C=collections.Counter()
def hooked(st):
    nx=orig(st)
    if st[0]=='C' and nx[0]=='Yg' and nx[1]==3 and all(d==0 for d in nx[2]):
        C[('nest', 'Xfront' if st[3].startswith('0010110') else 'F', st[1], len(st[2]))]+=1
    return nx
a.fstep=hooked
for j in (0,1):
    for h in range(7): a.solve((j,h))
for k,v in sorted(C.items(),key=str): print(k,v)
print('total nests',sum(C.values()))
