import pickle,glob,sys,collections
sys.set_int_max_str_digits(0); sys.setrecursionlimit(10**6)
from tower import isH
def m2(x,k):
    M=1<<k
    if not isH(x): return x%M
    return sum(c*pow(2,e,M) for e,c in x.t if not isH(e))%M
def sgn(v,k): M=1<<k; return v-M if v>M//2 else v
def big(n): return isH(n) or n>10**6
cnt=collections.Counter(); ex={}
for fn in sorted(glob.glob('marg5_*.pkl')):
    d=pickle.load(open(fn,'rb'))
    for i,e in enumerate(d):
        if e['kind']!='XRUN' or e['T'] is None or not isH(e['c']): continue
        R=e['R']; idx=[j for j,(a,b) in enumerate(R) if big(b)]
        if idx:
            j=idx[-1]; S=tuple(R[j+1:]); blk=R[j][0]
            Sd=tuple((a,b) for a,b in S)
        else: S=('noblock',); blk=None; Sd=S
        F=tuple((a,'B' if big(b) else b) for a,b in e['F'][:4])
        key=(e['r'],blk,Sd,sgn(m2(e['T'],10),10),sgn(m2(e['c'],10),10),F)
        cnt[key]+=1; ex.setdefault(key,(fn,i))
for k,v in sorted(cnt.items(),key=lambda x:-x[1]): print(v,k,ex[k])
