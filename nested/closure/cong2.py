import pickle,glob,sys
sys.set_int_max_str_digits(0); sys.setrecursionlimit(10**6)
from tower import isH
def lead(x):
    e,c=x.t[0]; return e,c
def odd(n):
    a=0
    while n%2==0: n//=2; a+=1
    return n,a
for fn in sorted(glob.glob('marg5_*.pkl')):
    d=pickle.load(open(fn,'rb'))
    for i,e in enumerate(d[:40]):
        if e['kind']!='XRUN' or e['T'] is None or not isH(e['c']): continue
        T,c=e['T'],e['c']; c2=2*c
        eT,aT=lead(T); ec,ac=lead(c2)
        de=eT-ec
        o1,s1=odd(aT); o2,s2=odd(ac)
        print(fn[6:-4],i,'dexp',de if not isH(de) else 'H','oddT',o1%3,o1%9,'odd2c',o2%3,o2%9,'shift', (de+s1-s2) if not isH(de) else 'H', 'T terms',len(T.t),'c terms',len(c2.t))
