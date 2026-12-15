import random, sys, collections, re
from turn import turnaround
from tokpat import tok
def rwm(): return '00'+'101010'*random.randint(0,2)+'1010'
random.seed(int(sys.argv[1])); pats=collections.Counter(); bad=collections.Counter(); n=0
for trial in range(int(sys.argv[2])):
    T='0010'
    for it in range(int(sys.argv[3])):
        if random.random()<float(sys.argv[4]):
            full='0'+''.join(rwm() for _ in range(random.randint(0,2)))+T
            if (full+'0000').startswith('0001'):
                # nest: Y with R=full[4:], same as a turnaround from Yg; emulate by S-context: Yg left = enc S+'01110'
                R=full[4:]
                # run from Yg config: reuse turnaround with T' that reproduces? simpler: Y->C rule via TM
                from fz import TR
                L='111'+'011'*3+'01110'; tape=list(L+R+'0'*30); pos=len(L); st='F'
                import re
                for k in range(500):
                    b=int(tape[pos])
                    if TR[st,b] is None: print('HALT in nest emu, T=',T[:40],'R=',R[:40]); sys.exit()
                    w,d,ns=TR[st,b]; tape[pos]=str(w); pos+=d; st=ns
                    if st=='D' and tape[pos]=='0' and re.fullmatch(r'1+?(?:0(?:111)*11)*',''.join(tape[:pos]).lstrip('0')): break
                T=''.join(tape[pos+1:]).rstrip('0'); pats['NEST->'+tok(T[:40])]+=1; continue
        S=[random.choice([0,1,1,2,3]) for _ in range(4)]
        res=turnaround(S,T)
        if res[0] in ('HALT','MAX'): bad[res[0]+' '+T[:30]]+=1; break
        nT=res[3]
        if nT=='' : nT='0010'   # P end: next C has T0
        pats[tok(T[:40])+' => '+tok(nT[:40])]+=1
        T=nT; n+=1
        if len(T)>3000: break
print(n,'bad',bad.most_common(5)); print(len(pats))
for p,c in pats.most_common(int(sys.argv[5])): print(c,p)
