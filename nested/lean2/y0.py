from conc import *
pad=40
def enc(ds): return ' '.join('0 '+'1 '*(3*d+2) for d in ds)
for ds,R in [([1,0],"0 0 1 0 1 0 0 0 1 0 1 0"),([1,2],"0 0 1 0 1 0 0 0 1 0 1 0"),([1,0,1],"0 0 1 0 1 0 0 0 1 0 1 0"),([1,0],"0 0 1 0 1 0 1 0 1 0 0 0 1 0 1 0"),([1,0],"0 0 1 0 1 0 1 0 1 0 1 0 1 0 1 0 0 0 1 0 1 0")]:
    s="1 1 1 "+enc(ds)+" 0 1 1 1 0 F> 0 "+R
    n0=len(s.split('F>')[0].split())
    res=run(s,lambda t,p,st,k: k>30 and st in('E','F','B') and p>=pad+n0-2,maxsteps=3000)
    tape,pos,st,k=res
    print(ds,R,'\n   ',k,show(tape,pos,st,pad,pad+70))
