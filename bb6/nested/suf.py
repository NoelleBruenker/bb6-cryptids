from counter import counter
def proc(Z,a=1001,r=99):
    """run counter on [a]+Z until the suffix is all odd; return steps, increment to a, final suffix"""
    D=[a]+list(Z); t=0
    while any(d%2==0 for d in D[1:]):
        c=counter(r,D); r,D=c[0],list(c[1]); t+=1
    return t,D[0]-a,tuple(D[1:])
if __name__=='__main__':
    for x in range(0,9):
        for b in range(0,5):
            t,c,Z=proc([x]+[1]*b)
            print('x',x,'b',b,'steps',t,'inc',c,'final',''.join(map(str,Z)))
