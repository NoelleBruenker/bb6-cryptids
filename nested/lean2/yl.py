from conc import *
pad=40
for n in range(0,8):
    s="1 1 0 1 1 1 0 F> 0 "+"1 0 "*n+"0 0 1 0 1 0"
    L=len("1101110")
    res=run(s,lambda t,p,st,k: k>0 and st=='D' and p<pad+L-4,maxsteps=5000)
    tape,pos,st,k=res
    print(n,k,show(tape,pos,st,pad,pad+40))
