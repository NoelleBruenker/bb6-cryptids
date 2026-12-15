import random,collections,sys
from pp import run
random.seed(int(sys.argv[1])); stat=collections.Counter(); ex={}
for it in range(int(sys.argv[2])):
    m=random.choice([1,3,5,7,9,11])
    L=random.randint(1,int(sys.argv[3])); p=random.choice([0,0.02,0.05,0.1,0.3,0.6])
    ks=[random.choice([1,1,2,3]) if random.random()<p else 0 for _ in range(L)]
    # truncate frame to try exhaustion: run full, find overflow word c, then rerun with frame cut to c+1 and c
    R=run(m,ks)
    if R['ph']=='end': stat['end']+=1; continue
    stat[('ovf',R['ph'])]+=1
    c=R['c']
    for cut in (c,c+1,c-1):
        if cut<0: continue
        R2=run(m,ks[:cut])
        if R2['ph']!='end':
            nest=R2['r']%6==0 and all(d%2 for d in R2['D'])
            ex_=R2['c']>=cut-1
            key=('cut',R2['ph'],'nest' if nest else 'oth','exh' if ex_ else 'mid','quick' if not any(ks[:cut]) else 'nonq')
            stat[key]+=1; ex.setdefault(key,(m,cut,R2['r'],len(R2['D']),[i for i,k in enumerate(ks[:cut]) if k][:8]))
for k,v in sorted(stat.items(),key=str): print(k,v,ex.get(k,''))
