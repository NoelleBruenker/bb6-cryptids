import pickle,glob,sys,collections
sys.set_int_max_str_digits(0); sys.setrecursionlimit(10**6)
from tower import isH
from cong1 import m2
for fn in sorted(glob.glob('marg5_*.pkl')):
    d=pickle.load(open(fn,'rb'))
    cnt=collections.Counter(); bad=[]
    for i,e in enumerate(d):
        if e['kind']!='XRUN' or e['T'] is None: continue
        T,c=e['T'],e['c']
        tower=isH(c)
        diff=T-2*c
        small = (not isH(diff)) and abs(diff)<1000
        res=m2(diff,8)
        cnt[(tower, 'small' if small else 'big', res if tower else '-')]+=1
        if small: bad.append((i,diff))
    print(fn, dict(cnt), 'small diffs:',bad[:5])
