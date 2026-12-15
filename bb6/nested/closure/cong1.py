import pickle,glob,sys
sys.set_int_max_str_digits(0); sys.setrecursionlimit(10**6)
from tower import isH
def m2(x,k):
    M=1<<k
    if not isH(x): return x%M
    s=0
    for e,c in x.t:
        if isH(e): continue
        s+=c*pow(2,e,M)
    return s%M
for fn in sorted(glob.glob('marg5_*.pkl')):
    d=pickle.load(open(fn,'rb'))
    out=[]
    for i,e in enumerate(d[:40]):
        if e['kind']!='XRUN' or e['T'] is None: continue
        T,c=e['T'],e['c']
        out.append((i, m2(T,8), m2(2*c,8), (m2(T,8)-m2(2*c,8))%256, 'big' if isH(c) else c.bit_length()))
    print(fn); [print('   ',o) for o in out[:12]]
