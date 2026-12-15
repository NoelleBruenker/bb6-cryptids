from full import fstep, Halt
import full
for (j,ks,fold,parent) in [(2,(2,2,1),1,'0010100010'),(2,(2,2,2),1,'0010100010'),(2,(2,2,1),4,'00101010100010')]:
    st=('C',6*j+6,[2*k+1 for k in ks],'00'+'10'*fold+parent)
    try:
        for it in range(20000): st=fstep(st)
        print(j,ks,fold,parent,'ok 20000', full.FB)
    except Halt as h: print(j,ks,fold,parent,'HALT',h)
    except Exception as e: print(j,ks,fold,parent,'EXC',e)
