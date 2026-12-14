import sys
from oracle import encode
from tm import *
args=eval(sys.argv[1]); a,b=int(sys.argv[2]),int(sys.argv[3])
t,p,s=encode(*args); m=TM(t,p,s)
while m.n<b:
    if m.n>=a: print('%4d'%m.n, m.show(-2,None))
    if not m.step(): print('HALT');break
