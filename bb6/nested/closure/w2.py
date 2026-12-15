import sys, collections, re
from full import *
from parity import front
from phi import phi
def toks(T,n=6):
    out=[];i=0
    while i<len(T) and len(out)<n:
        m=re.match(r'00((?:10)+)',T[i:])
        if m:
            k=len(m.group(1))//2; out.append('W%d'%k); i+=m.end(); continue
        if T.startswith('0010110',i): out.append('X'); i+=7; continue
        out.append(T[i]); i+=1
    return ' '.join(out)
tab=collections.Counter()
starts=[('P',r,[1]*m+x,'') for r in (6,12,18) for m in range(1,11) for x in ([],[3],[1,3],[0,1],[5])]
for st in starts:
    try:
        for it in range(1500):
            if st[0]=='C' and front(st[3])=='W2' and len(st[3].rstrip('0'))>4:
                tab[(phi(st[2])%2, toks(st[3]+'0'))]+=1
            st=fstep(st)
    except Exception: pass
for k,v in sorted(tab.items(), key=lambda x:(x[0][0],-x[1]))[:40]: print(v,k)
