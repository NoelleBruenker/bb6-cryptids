import sys, collections
from full import *
from parity import front
tab=collections.Counter()
starts=[('P',r,[1]*m+x,'') for r in (6,12,18,24,30) for m in range(1,15) for x in ([],[3],[1,3],[0,1],[2],[5])]
for st in starts:
    seq=[]; prev=None
    try:
        for it in range(3000):
            if st[0]=='C':
                nested = prev is not None and prev[0]=='C' and False
                seq.append([front(st[3]), bool(st[2]) and all(d%2 for d in st[2]), False, len(st[3].rstrip('0'))>4])
                lastC=len(seq)-1
            if st[0]=='C':
                nx=fstep(st)
                if nx[0]=='Yg' and nx[1]==3 and all(d==0 for d in nx[2]):  # nest begins after this C
                    seq[-1][2]=True
                st=nx; continue
            st=fstep(st)
    except Exception: pass
    # nest start: the C after a nest-begin C has index i+1
    for i,(f,w,nb,more) in enumerate(seq):
        if nb:
            # walk forward until next wrap or next event
            for j in range(i+1,len(seq)):
                if seq[j][1]:
                    tab[('nest->first wrap parity', (j-(i+1))%2, seq[j][0], 'more' if seq[j][3] else 'end')]+=1; break
        if w:
            for j in range(i+1,len(seq)):
                if seq[j][2]: break
                if seq[j][1]:
                    tab[('wrap->next wrap parity',(j-i)%2, seq[j][0], 'more' if seq[j][3] else 'end', 'from-more' if more else 'from-end')]+=1; break
for k,v in sorted(tab.items()): print(v,k)
