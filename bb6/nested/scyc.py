from sym import step,norm
def S(a,j,B1,B2,y=5): return norm([[y,1],[1,a],[2,1],[0,1],[1,j],[0,4],[1,B1],[0,2],[1,B2]])
def find(R,a,j):
    want=[[1,a],[2,1],[0,1],[1,j],[0,4]]
    return R[1:6]==want if j>0 else R[1:5]==[[1,a],[2,1],[0,1],[0,4]]
for j in range(1,6):
  for B1 in [40,41]:
    R=S(6,j,B1,0); r=3; steps=0; ops=0
    while ops<5000:
        r,R,t=step(r,R); steps+=t; ops+=1
        if R[1:6]==[[1,5],[2,1],[0,1],[1,j+1],[0,4]]: break
    tail=R[6:]
    print('j',j,'B1',B1,'ops',ops,'tail',[(d,c if c<10**6 else 'N%d'%c.bit_length()) for d,c in tail], 'B2-exact-log', tail[-1][1].bit_length())
    if len(tail)==3: 
        b1=tail[0][1]; b2=tail[2][1]
        # express b2 relative to powers of 2 of B1
        import math
        print('   B1 change',b1-B1,'  B2 = ',b2, ' / 2^B1 =', b2/2**B1)
