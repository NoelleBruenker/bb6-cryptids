import sys,itertools
from pp import run
from pp2 import nest_check
L=int(sys.argv[1]); fails=0; tot=0; worst=10**9
for m in [1,3,5,7]:
  for n_app in [1,2]:
    for pos in itertools.combinations(range(L),n_app):
      for kk in itertools.product([1,2,3],repeat=n_app):
        ks=[0]*(L+400)
        for p,k in zip(pos,kk): ks[p]=k
        R=run(m,ks)
        if R['ph']=='end' or R['r']%6: continue
        R2=nest_check(R); tot+=1
        f=len(R['D'])
        if R2['ph']!='end':
            fails+=1; print('FAIL',m,pos,kk,R['r'],f,R['D'][:30],'c2',R2['c'],flush=True)
        else:
            pass
print('tot',tot,'fails',fails)
