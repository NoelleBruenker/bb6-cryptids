import sys,random
from collections import Counter,defaultdict
from msim import rule
random.seed(7); C=defaultdict(Counter)
def feats(D,r):
    odd=sum(d%2 for d in D)
    return {'len%2':len(D)%2,'sum%2':sum(D)%2,'nodd%2':odd%2,'nev%2':(len(D)-odd)%2,'last%2':D[-1]%2 if D else -1,'r%6':r%6,
            'sum+len%2':(sum(D)+len(D))%2, 'alt':sum(d*(-1)**i for i,d in enumerate(D))%2,
            'altR':sum(d*(-1)**i for i,d in enumerate(reversed(D)))%2,'(sum+r/3)%2':(sum(D)+r//3)%2,'(len+r/3)%2':(len(D)+r//3)%2}
for it in range(400):
    r=random.choice([6,12,18,24,30,9,15,21]); n=random.randint(1,25)
    s=('Dp',r,tuple([random.choice([1,1,1,3,5,7]) for _ in range(n)]),'',())
    for k in range(200000):
        p=rule(s); s=p[1]
        ph,r,D,pre,F=s
        if ph in('X','Y') or (ph=='Dp' and F):
            for f,v in feats(D,r).items(): C[ph+('F' if ph=='Dp' else ''),f][v]+=1
        if ph in('Dp','Q') and not F and pre=='' and k>0: break
for k in sorted(C): print(k,dict(C[k]))
