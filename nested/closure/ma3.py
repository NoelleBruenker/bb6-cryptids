import sys,pickle,math,glob; sys.set_int_max_str_digits(0); sys.setrecursionlimit(10**6)
from tower import H,isH
def lg(x):
    """approx log2 as (symbolic-exp, float) : returns (E, f) meaning log2 x ~ E + f, E int or H"""
    if not isH(x): return (0, math.log2(x)) if x>0 else (0,float('-inf'))
    e,c=x.t[0]
    return (e, math.log2(c)) if c>0 else (e,float('nan'))
def ratio(a,b):
    ea,fa=lg(a); eb,fb=lg(b)
    d=ea-eb
    if isH(d): return 'H'+('+' if d.sign()>0 else '-')
    return d+fa-fb
def shortn(x):
    return x if not isH(x) else 'H'
for fn in sorted(glob.glob('marg5_*.pkl')):
    d=pickle.load(open(fn,'rb')); print('=====',fn,len(d))
    for i,e in enumerate(d):
        if e['kind']!='XRUN': continue
        c=e['c']; T=e['T']
        if T is None: print(i,'T None'); continue
        r=ratio(T,2*c)
        print(i,'r',e['r'],'u==2c',e['u']==2*c,'log2(T/2c)=',r if isinstance(r,str) else round(r,3),'|c|~',lg(c)[0] if isH(c) else c.bit_length())
