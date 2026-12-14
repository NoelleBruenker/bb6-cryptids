from conc import *
for m in range(1,12):
    s="1111111 111 A> 0 0 1 0 0 0 "+"1 0 "*m+"0 0 1 0 1 0 0 0 1 0 1 0"
    pad=40
    res=run(s,lambda t,p,st,n: n>0 and st=='F' and p>pad+10,maxsteps=5000)
    tape,pos,st,n=res
    print(m,n,show(tape,pos,st,pad,pad+50))
