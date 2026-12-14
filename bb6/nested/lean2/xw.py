from conc import *
for m in range(1,7):
    s="1111111 111 A> 0 0 "+"1 0 "*m+"0 0 1 0 1 0 0 0 1 0 1 0"
    pad=40; L0=10
    # stop at first time state F or E reached with head right of start
    res=run(s,lambda t,p,st,n: n>0 and st in ('F','E') and p>pad+10,maxsteps=2000)
    tape,pos,st,n=res
    print(m,n,show(tape,pos,st,pad,pad+40))
