import sys
from oracle import encode
from tm import TM
from ms import macro_run
args=eval(sys.argv[1]); N=int(sys.argv[2])
t,p,s=encode(*args); m=TM(t,p,s)
out=[]
def cb(n,st): out.append((n,st))
macro_run(0,[],N,tape=m,cb=cb)
for n,st in (out[:int(sys.argv[3])] if int(sys.argv[3])>0 else out[int(sys.argv[3]):]):
    print(n,st[0],st[1],st[2][:14],repr(st[4][:30]),st[5][:10])
print('total macro',len(out),'steps',m.n)
