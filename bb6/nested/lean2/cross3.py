from conc import *
pad=40
for m in [2,5,8]:
    word="0 0 "+"1 0 "*m
    s="1 1 1 1 1 1 1 1 A> "+word+"0 0 1 0 1 0 0 0 1 0 1 0"
    n0=8; wl=2+2*m
    res=run(s,lambda t,p,st,k:(k>0 and st=='A' and p>=pad+n0+wl-4),maxsteps=3000)
    tape,pos,st,k=res
    lt=''.join(map(str,tape[pad+5:pos])); rt=''.join(map(str,tape[pos:pos+14]))
    print(m,k,'L111+',lt,st+'>',rt)
