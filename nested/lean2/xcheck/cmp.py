import json,ast,collections
py=json.load(open('py.json'))
import re
ln=[]
for blk in re.findall(r'^\[.*?\]$', open('lean.out').read(), re.S|re.M): ln+=ast.literal_eval(blk)
c=collections.Counter()
for (st,o),l in zip(py,ln):
    pyv='none' if o in ('gap','exc',None) else '%d %s %s'%(o[1],str(o[2]),o[3].rstrip('0'))
    lv=l
    if lv!='none':
        a,b=lv.split(' [',1); dsx,T=b.rsplit('] ',1) if '] ' in b else (b[:-1],'')
        lv='%s [%s %s'%(a,dsx+']',T.rstrip('0'))
    c[('same' if pyv==lv else 'DIFF', pyv=='none', lv=='none')]+=1
    if pyv!=lv and c['shown']<5: c['shown']+=1; print(st,'\n py',pyv,'\n ln',lv)
print(dict(c))
