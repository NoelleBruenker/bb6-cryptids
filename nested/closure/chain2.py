from macro import *
st=('Yg',6,[1],'0100010110'+'0010')
for it in range(40):
    try: nx=step(st)
    except Gap as g: print('GAP',g); break
    print(it,st[0],st[1],st[2],repr(st[3][:50])); st=nx
