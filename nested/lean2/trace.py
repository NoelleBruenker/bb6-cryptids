from conc import *
import sys
pad=40
s=sys.argv[1]; n=int(sys.argv[2])
left,st,right=parse(s)
tape=[0]*pad+left+right+[0]*pad; pos=pad+len(left)
for k in range(n+1):
    print(k, show(tape,pos,st,pad-2,pad+len(left)+len(right)+3))
    a=T[(st,tape[pos])]
    if a is None: print('HALT'); break
    w,d,ns=a; tape[pos]=w; pos+=1 if d=='R' else -1; st=ns
