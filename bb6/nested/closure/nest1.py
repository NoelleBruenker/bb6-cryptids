from fz import *
import collections
ds=[int(x) for x in sys.argv[2].split(',')]; r=int(sys.argv[1])
t='1'*r+enc(ds)+'01'; out,why=run(t+'0'*10,len(t),'B',int(sys.argv[3]))
print(why,len(out))
seq=[c[0] for n,c in out]
print(''.join({'P':'P','Q':'Q','Dp':'d','Y':'y','X':'x'}[s] for s in seq)[:400])
for n,(ph,l,rr) in out[:60]:
    print(n,ph,l[-30:],'|',rr[:60])
