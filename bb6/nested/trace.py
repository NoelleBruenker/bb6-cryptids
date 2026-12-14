import sys
def step(S):
    """one counter step with absorbing left; returns (S', inc_to_left) or None if all odd"""
    S=list(S)
    i=len(S)-1
    while i>=0 and S[i]%2==1: i-=1
    if i<0: return None
    x=S[i]; tail=S[i+1:]
    U=[]
    for d in tail: U+=[0]*(d-1)+[1]
    if x==0:
        # digit vanishes, left gets +2
        if i>0: S2=S[:i-1]+[S[i-1]+2]+U; inc=0
        else: S2=U; inc=2
    else:
        new=[0]*(x-1)+[1]+U
        if i>0: S2=S[:i-1]+[S[i-1]+1]+new; inc=0
        else: S2=new; inc=1
    return S2,inc
def run(S):
    out=[tuple(S)]
    while True:
        r=step(S)
        if r is None: return out
        S=r[0]; out.append(tuple(S))
if __name__=='__main__':
    for S in [eval(a) for a in sys.argv[1:]]:
        tr=run(S); print(len(tr)-1)
        for s in tr: print('  ',s)
