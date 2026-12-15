import sys,pickle; sys.set_int_max_str_digits(0)
from tower import isH
fn=sys.argv[1]
d=pickle.load(open(fn,'rb'))
def sh(R): return ' '.join((f'{a}^{"H" if isH(b) else b}' if (isH(b) or b!=1) else f'{a}') for a,b in R)
for i,e in enumerate(d):
    print(i,e['kind'],'r',e['r'],'->',e.get('r2'),'| R:',sh(e['R']))
    if e['kind']=='PURE': print('     out:',sh(e['out']))
    else: print('     F:',sh(e['F']),' c:',e['c'] if not isH(e['c']) else e['c'])
