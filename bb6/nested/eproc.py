from sym import step,norm
def eproc(P,B1=40,B2=0,a=1001,maxops=10**5):
    R=norm([[a,1]]+[[d,1] for d in P]+[[1,B1],[3,1],[1,B2]]); r=99; ticks=0; ops=0
    while True:
        i=len(R)-1
        while i>=0 and R[i][0]%2==1: i-=1
        if i<=0 and not (i==0 and R[0][1]>1): break
        # count a tick when the step is inside P (left of the 1^B1 3 tail)
        x=step(r,R,accel=True); r,R,t=x; ops+=1
        if ops>maxops: return None
    # parse
    j=max(k for k,(d,c) in enumerate(R) if d==3 and k>0)
    B2n=R[j+1][1] if j+1<len(R) else 0
    B1n=R[j-1][1] if R[j-1][0]==1 else 0
    P2=[]
    for d,c in R[1:j-1 if R[j-1][0]==1 else j]: P2+=[d]*c
    return dict(ops=ops,inc=R[0][0]-a if R[0][1]==1 else None,P=tuple(P2),B1=B1n,B2=B2n)
if __name__=='__main__':
    import re
    def s(P): return re.sub(r'1{5,}',lambda m:'[1^%d]'%len(m.group()),''.join(map(str,P)))
    for P in [(2,),(4,),(0,),(0,0),(0,0,0),(0,0,0,0),(0,0,0,0,0),(0,2),(1,0,2),(1,1,0,2),(1,1,1,0,2),(1,2),(1,1,2),(1,1,1,2),(1,0,0),(1,1,0,0),(1,1,1,0,0)]:
        for B1 in [30,31]:
            x=eproc(P,B1=B1)
            print(P,'B1',B1,'->', x and (x['ops'],x['inc'],s(x['P']),'B1',x['B1'],'B2',x['B2'] if x['B2']<10**6 else '~2^%d'%x['B2'].bit_length()))
