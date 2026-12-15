import re
import sys, collections
from full import *
from parity import front
pat=collections.Counter(); patok=collections.Counter()
starts=[('P',r,[1]*m+x,'') for r in (6,12,18,24) for m in range(1,14) for x in ([],[3],[1,3],[0,1],[2])]
for st in starts:
    seq=[]
    try:
        for it in range(3000):
            if st[0]=='C': seq.append((front(st[3]), bool(st[2]) and all(d%2 for d in st[2]), st[1]))
            st=fstep(st)
    except Exception: pass
    wraps=[i for i,(f,w,r) in enumerate(seq) if w]
    for i,(f,w,r) in enumerate(seq):
        if f!='X': continue
        nx=[j for j in wraps if j>i]
        if not nx: continue
        j=nx[0]; s=''.join({'F':'f','X':'x','W2':'w'}.get(seq[k][0],'?') for k in range(i,j+1))
        key=s if len(s)<30 else s[:12]+'...'+s[-12:]
        if (j-i)%2==0: pat[key]+=1
        else: patok[re.sub(r'(xf)+','(xf)*',s)[:40]]+=1
import re
print('EVEN (exceptions):'); [print(' ',v,k) for k,v in pat.most_common(12)]
print('ODD:'); [print(' ',v,k) for k,v in patok.most_common(8)]
