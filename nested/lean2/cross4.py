from conc import *
pad=40
for m in range(1,10):
    word="0 0 "+"1 0 "*m
    s="0 1 1 1 1 1 1 1 1 1 1 A> "+word+"0 0 1 0 1 0 1 0 0 0 1 0 1 0"
    n0=11; wl=2+2*m
    def stop(t,p,st,k):
        return k>0 and p>pad+n0+wl-3 and st in ('A','E','F','B','D') and ((st=='A' and t[p-3:p]==[1,1,1] and t[p:p+2]==[0,0]) or st in ('E','F'))
    res=run(s,stop,maxsteps=3000)
    tape,pos,st,k=res
    lt=''.join(map(str,tape[pad+8:pos])); rt=''.join(map(str,tape[pos:pos+16]))
    print(m,m%3,k,'..111+',lt,st+'>',rt)
