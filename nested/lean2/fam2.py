from conc import *
pad=40
def go(s,stopfn,mx=400):
    res=run(s,stopfn,maxsteps=mx)
    if res is None: return None
    tape,pos,st,k=res
    return k,show(tape,pos,st,pad,pad+45)
# left-start pieces: run until state D moving left of start
for s in ["1 1 1 0 1 1 1 1 1 0 1 1 1 0 F> 0 0 0 1 0 1 0 0 0 1 0 1 0",
          "1 1 1 0 1 1 1 1 1 0 1 1 E> 0 0 0 1 0 1 0 0 0 1 0 1 0",
          "1 1 1 0 1 1 1 1 1 0 1 1 E> 0 1 0 0 0 1 0 1 0"]:
    n0=len(s.split('>')[0].replace(' ','').rstrip('EF'))
    print(s); print('  ->',go(s,lambda t,p,st,k: k>0 and st=='D' and p<pad+n0-5))
