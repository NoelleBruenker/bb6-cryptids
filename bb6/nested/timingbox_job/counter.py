def counter(r,ds):
    """one ordinary sweep (bbe's `next`, phase P part). returns (r',ds') or a left-end tag"""
    i=len(ds)-1; ks=[]
    while i>=0 and ds[i]%2==1: ks.insert(0,(ds[i]-1)//2); i-=1
    tail=sum(([0]*(2*k)+[1] for k in ks),[])
    if i<0: return ('leftend',)
    b=ds[i]; pre=ds[:i]
    if not pre:
        if b==0: return (r+6, ([0]*(2*ks[0]) + sum(([1]+[0]*(2*k) for k in ks[1:]),[]) + [1]) if ks else [])  # rawD
        return (r+3, [0]*(b-1)+[1]+tail)
    a=pre[-1]; Y=pre[:-1]
    if b==0: return (r, Y+[a+2]+tail)
    return (r, Y+[a+1]+[0]*(b-1)+[1]+tail)
