import itertools,collections,sys
from pp import run
def ksof(D): return [(d-1)//2 for d in D]
stat=collections.Counter(); ex={}
for m in (1,3,5,7):
  for L in range(0,13):
    for ks in itertools.product((0,1,2),repeat=L) if L<=8 else itertools.product((0,1),repeat=L):
      R=run(m,list(ks),maxc=10**5)
      if R['ph']=='end': stat['end']+=1; continue
      off=R['c']-L
      r=R['r']; D=R['D']
      nest = r%6==0 and all(d%2 for d in D)
      key=(R['ph'],'nest' if nest else 'other', 'exh' if off>=0 else 'mid')
      stat[key]+=1
      if nest and off>=0:
          # child level
          cks=ksof(D); j=(r-6)//6
          if not cks: stat['child_empty']+=1; ex.setdefault('child_empty',(m,ks,R)); continue
          C=run(2*j+1,cks[1:])
          ck=('child',C['ph'],'exh' if C['ph']!='end' and C['c']>=len(cks)-1 else ('end' if C['ph']=='end' else 'mid'))
          stat[ck]+=1; ex.setdefault(ck,(m,ks,r,D,C['r'],C['c'],len(cks)))
for k,v in sorted(stat.items(),key=str): print(k,v,str(ex.get(k,''))[:200])
