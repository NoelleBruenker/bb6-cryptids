import sys,pickle; sys.set_int_max_str_digits(0)
sys.path.insert(0,'clos')
from phi import phi
from tower import isH
d=pickle.load(open(sys.argv[1],'rb'))
def ex(R): return [a for a,b in R for _ in range(b)]
def split(R):
    i=next(k for k,(a,b) in enumerate(R) if isH(b) or b>1000)
    return ex(R[:i]),R[i:]
for idx in map(int,sys.argv[2:]):
    R=d[idx]['R']; P,tail=split(R)
    print(idx,d[idx]['kind'],'tail',[(a,'H' if isH(b) else b) for a,b in tail])
    # replace big counts by small j and fit a*2^j+b for first block, others set to 0..? test dependence
    sm=[(a,b) for a,b in tail]
    def val(js):
        L=list(P); k=0
        for a,b in tail:
            if isH(b) or b>1000: L+= [a]*js[k]; k+=1
            else: L+=[a]*b
        return phi(L)
    nb=sum(1 for a,b in tail if isH(b) or b>1000)
    import itertools
    # coefficient of leading: vary last block j_last, earlier fixed small
    base=[0]*nb
    for j in range(3):
        print('   js',[j]+[0]*(nb-1),val([j]+[0]*(nb-1)))
    print('   phi(P)=',phi(P),' len P',len(P))
