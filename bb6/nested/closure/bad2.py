import sys,io
_o=sys.stdout; sys.stdout=io.StringIO()
from frame2 import gram
sys.stdout=_o
from full import fstep, Halt
import full
for (r,n,tail) in [(18,11,'0010101010'+'0010'),(18,12,'0010'),(24,11,'0010101010'+'0010')]:
    st=('C',r,[1]*n,tail); nb=0; first=None
    try:
        for it in range(30000):
            if st[0]=='C' and not gram(st[3]):
                nb+=1; first=first or (it,st[1],st[2][-6:],st[3][:30])
            st=fstep(st)
        print(r,n,'ok; grammar violations',nb,first, dict(full.FB))
    except Halt as h: print(r,n,'HALT',h)
