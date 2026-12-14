# doubling-map picture: at resets of type (a>=2, w=1) the new config is (a',b0,w') with b0=1 (M1) / 3 (M2).
# x = w'/T should behave like the doubling map x -> 2x mod 1
import sys; sys.path.insert(0,'.')
from tm import rules1,rules2
which=sys.argv[1]; NE=int(sys.argv[2])
rule={'1':rules1,'2':rules2}[which]; c={'1':(0,1,1),'2':(0,2,2)}[which]
T=lambda c:2*c[0]+c[1]+c[2]+1
resets=0; xs=[]
while resets<NE:
    a,b,w=c
    if a>=1 and w>=2:
        m=min(a,w//2); c=(a-m,b+4*m,w-2*m); continue
    r=rule(a,b,w)
    if not (w>=2 and not (a==0 and b%2==0 and w<4)):
        resets+=1
        if r!='halt' and r[0]>=0: xs.append(r[2]/T(r))
    c=r
xs=xs[1000:]
import statistics as S
dec=[0]*10
for x in xs: dec[min(int(x*10),9)]+=1
err=[abs(xs[i+1]-(2*xs[i])%1) for i in range(len(xs)-1)]
err.sort()
print('M'+which,'deciles of x',[round(d/len(xs),3) for d in dec],
      ' |x_{n+1} - 2x_n mod 1|: median',f'{err[len(err)//2]:.2e}','90%',f'{err[int(.9*len(err))]:.2e}','99%',f'{err[int(.99*len(err))]:.2e}')
import collections
bins=collections.defaultdict(list)
for i in range(len(xs)-1): bins[int(xs[i]*20)].append(xs[i+1])
print(' x_n bin -> median x_{n+1}, spread(10-90%)')
for k in sorted(bins):
    v=sorted(bins[k]); print(f'  [{k/20:.2f},{(k+1)/20:.2f}) -> {v[len(v)//2]:.3f}  ({v[len(v)//10]:.3f}..{v[9*len(v)//10]:.3f})  n={len(v)}')
