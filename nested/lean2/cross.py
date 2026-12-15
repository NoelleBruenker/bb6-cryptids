from conc import *
pad=40
for m in range(1,12):
    word="0 0 "+"1 0 "*m
    s="1 1 1 1 1 1 1 1 1 1 1 A> "+word+"0 0 1 0 1 0 0 0 1 0 1 0"
    n0=11; wl=2+2*m
    hits=[]
    def stop(t,p,st,k):
        return k>0 and p>=pad+n0+wl-2 and st in 'ABCDEF' and p<=pad+n0+wl+3 and len(hits)==0 and (hits.append(1) or True) if False else (k>0 and p==pad+n0+wl+3)
    res=run(s,stop,maxsteps=3000)
    if res is None: print(m,'none'); continue
    tape,pos,st,k=res
    print(m,k,show(tape,pos,st,pad,pad+n0+wl+16))
