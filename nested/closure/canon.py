from fz import *
import collections
W=r'(?:00(?:10)+)'
G={'X':r'(?:10)+'+W+r'*0*','Y':r'00(?:10)*'+W+r'*0*','Dp':r'0(?:10)*'+W+r'*0*','P':'0*','Q':'0*'}
res=collections.Counter(); bad=collections.Counter()
for r,ds in [(6,[1,1]),(6,[1,3]),(12,[1,5,1]),(6,[1,3,5])]:
    t='1'*r+enc(ds)+'01'; out,why=run(t+'0'*10,len(t),'B',int(sys.argv[1]))
    lastn=-9
    for n,(ph,l,rr) in out:
        canon = n-lastn>2
        lastn=n
        if not canon: continue
        ok=re.fullmatch(G[ph],rr+'0') is not None
        res[ph,ok]+=1
        if not ok: bad[ph,rr[:40]]+=1
print(res); print(bad.most_common(10))
