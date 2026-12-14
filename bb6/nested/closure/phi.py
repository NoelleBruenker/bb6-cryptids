def phi(S):
    # fold right to left; map (state; m, c) applied: value = m*Phi_state(prefix)+c
    st='E'; m=1; c=0
    for x in reversed(S):
        if st=='E':
            if x==1: ns,mm,cc='E',1,0
            elif x==0: ns,mm,cc='Z',1,0
            elif x%2==0: k=x//2; ns,mm,cc='W',2**(k-1),0
            else: k=(x-1)//2; ns,mm,cc='Z',2**k,-2**k
        elif st=='Z':
            if x%2==1: k=(x-1)//2; ns,mm,cc='Z',2**(k+1),1-2**(k+1)
            else: k=x//2; ns,mm,cc='W',2**k,1
        else:
            if x%2==1: k=(x-1)//2; ns,mm,cc='W',2**(k+1),2
            elif x==0: ns,mm,cc='Z',2,0
            else: k=x//2; ns,mm,cc='Z',2**(k+1),2-2**(k+1)
        # compose: new map = old applied after: value = m*(mm*P+cc)+c
        c=m*cc+c; m=m*mm; st=ns
    base={'E':0,'Z':1,'W':2}[st]
    return m*base+c
if __name__=='__main__':
    from pure import N
    import random
    bad=0
    for _ in range(2000):
        ds=[random.choice([0,1,1,2,3,4]) for _ in range(random.randint(1,7))]
        n=N(3,ds)
        # N stops also at raw events? compare only when no left-end event: use T def with absorbing boundary -> phi
    print(phi([0]*5), phi([0,0,0,1]), phi([1,1,0]))
