from conc import *
pad=40
for j in range(0,8):
    s="1 1 1 0 1 1 1 1 1 0 1 1 0 1 1 E> 1 0 "+"1 0 "*j+"0 0 1 0 1 0 0 0 1 0 1 0"
    L=len("111011111011011")
    res=run(s,lambda t,p,st,k: k>5 and st in('E','F') and p>pad+L-2,maxsteps=5000)
    tape,pos,st,k=res
    print(j,k,show(tape,pos,st,pad,pad+50))
