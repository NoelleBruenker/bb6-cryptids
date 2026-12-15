"""Pure counter run to bigend with chain acceleration.
At each op we record shape(r, digits, counts abstracted as exact if <=2 else 'M').
On the 3rd visit of a shape with count-delta vectors D1 (2nd-1st) and D2 (3rd-2nd), if every entry is
either constant (D2==D1) or doubling (D2==2*D1), we assume the pattern continues and jump k periods,
k limited so that decreasing (constant negative) entries stay >= 3."""
from sym import step, norm
from tower import isH, pow2
def shape(r,R): return (r,tuple((d if not isH(d) else 'H', c if (not isH(c) and c<=2) else 'M') for d,c in R))
def run_pure(r,R,max_ops=10**6,verbose=False,validate=None):
    seen={}; ops=0; jumps=0
    while True:
        x=step(r,R)
        if x is None: return r,R,ops,jumps
        r,R,_=x; ops+=1
        if ops>max_ops: raise TimeoutError('chain max ops')
        if any(isH(d) for d,c in R): continue
        sh=shape(r,R)
        cur=[c for d,c in R]
        if sh in seen:
            prev,D1=seen[sh]
            D2=[a-b for a,b in zip(cur,prev)]
            if D1 is not None and any(d!=0 for d in D2):
                kinds=[]; ok=True
                for a,b in zip(D1,D2):
                    if a==b: kinds.append('c')
                    elif b==2*a and b>0: kinds.append('g')
                    else: ok=False; break
                if ok:
                    ks=[]
                    for (d,c),dd,kd in zip(R,D2,kinds):
                        if kd=='c' and dd<0:
                            if isH(c) or isH(dd): ok=False; break
                            ks.append((c-3)//(-dd))
                    if ok and ks and min(ks)>=1:
                        k=min(ks)
                        newR=[]
                        for (d,c),dd,kd in zip(R,D2,kinds):
                            if kd=='c': newR.append([d,c+k*dd])
                            else: newR.append([d,c+dd*(pow2(k+1)-2)])
                        R=norm(newR); jumps+=1
                        if verbose: print('jump k',k,flush=True)
                        seen={}; continue
            seen[sh]=(cur,D2)
        else:
            seen[sh]=(cur,None)
