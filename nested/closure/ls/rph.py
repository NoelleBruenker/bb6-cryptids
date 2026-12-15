import sys,collections
sys.path.insert(0,'/mnt/project-files/bb6/nested/closure')
import full
exec(open('real.py').read().split('tok=re.compile')[0].split('import full')[1])
from ph import fk
c=0; last=None; ev=[]
for it in range(int(sys.argv[1])):
    nx=full.fstep(st)
    if st[0]=='C':
        c+=1
        if nx[1]%6!=st[1]%6 or (nx[0]=='Yg'): ev.append((it,c,st[1],nx[1],nx[0],fk(st[3]),st[2][:4],len(st[2])))
    st=nx
for e in ev[:60]: print(e)
print(len(ev))
