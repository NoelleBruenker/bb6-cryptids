import sys, collections
from full import *
pos=collections.Counter(); ex=[]
starts=[('P',r,[1]*m+x,'') for r in (3,6,12,18,24) for m in range(1,14) for x in ([],[3],[1,3],[5],[0,1],[2])]
for st in starts:
    try:
        hist=[]
        for it in range(3000):
            if st[0]=='C' and st[3].startswith('0010110'):
                ds=st[2]; ev=[i for i,d in enumerate(ds) if d%2==0]
                pos[('last-even-from-end', len(ds)-1-ev[-1] if ev else None)]+=1
                if len(ex)<6 and it>50: ex.append([ (h[0],h[1],h[2][-6:],h[3][:12]) for h in hist[-4:]]+[(st[0],st[1],st[2][-6:],st[3][:12])])
            hist.append(st); st=fstep(st)
    except Exception as e: pass
print(pos.most_common(10))
for e in ex: 
    for x in e: print('  ',x)
    print('--')
