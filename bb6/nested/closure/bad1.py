from full import fstep, Halt
import full
for (r,n,tail) in [(18,11,'0010101010'+'0010'),(24,11,'0010101010'+'0010'),(18,5,'0010101010'+'0010'),(18,6,'0010101010'+'0010')]:
    st=('C',r,[1]*n,tail)
    try:
        for it in range(30000): st=fstep(st)
        print(r,n,'ok 30000',dict(full.FB))
    except Halt as h: print(r,n,'HALT after TM steps (last leg)',h)
    except Exception as e: print(r,n,'EXC',e)
