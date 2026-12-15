from sym import step,norm
def ep(P,B1=40,B2=7,y=1001):
    R=norm([[y,1]]+[[d,1] for d in P]+[[1,B1],[3,1],[1,B2]]); r=99; ops=0; steps=0
    while any(d%2==0 for d,c in R[1:]):
        x=step(r,R)
        if x is None: break
        r,R,t=x; ops+=1; steps+=t
        if ops>10**5: return None
    inc=R[0][0]-y
    # tail
    assert R[-2]==[3,1], R[-3:]
    b2=R[-1][1]; b1=R[-3][1] if R[-3][0]==1 else 0
    Pf=[]
    for d,c in R[1:-3]: Pf+=[d]*c
    return ops,steps,inc,tuple(Pf),b1-B1,(b2-B2)
import re
def s(P): return re.sub(r'1{4,}',lambda m:'[1^%d]'%len(m.group()),''.join(map(str,P)))
if __name__=='__main__':
  for P in [(0,),(0,0),(0,0,0),(0,0,0,0),(0,0,0,0,0),(0,0,0,0,0,0),(2,),(4,),(6,),(1,0,0),(1,0,0,0,0),(1,1,0,0),(1,1,0,0,0,0),(1,1,1,0,0),(0,1,0,0,0,0),(0,1,1,0,0,0,0)]:
    for B1 in [40,41]:
        x=ep(P,B1)
        if x is None: print(P,'timeout'); continue
        ops,steps,inc,Pf,d1,d2=x
        print(s(P),'B1',B1,'ops',ops,'inc',inc,'final',s(Pf),'dB1',d1,'dB2/2^B1',d2/2**B1)
