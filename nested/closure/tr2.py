from macro import *
import sys
st=('P',int(sys.argv[1]),[int(x) for x in sys.argv[2].split(',')],'')
for it in range(int(sys.argv[3])):
    try: nx=step(st)
    except Gap as g: print('GAP',g); break
    if it>=int(sys.argv[4]): print(it,st[0],st[1],st[2],repr(st[3]))
    st=nx
