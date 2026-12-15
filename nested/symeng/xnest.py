import sys
sys.path.insert(0,'/home/claude/w/clos')
import macro4
W=lambda n:'00'+'10'*n
X=lambda j:'0010110'+'10'*j
for j in (0,1,2):
  for t in (5,8,10,12,16,20):
    T=X(0)+W(2)*t+X(0)+W(2)+W(1)
    s=('C',3,[0]*(2*j+1),T); n0=len(T); xend=len(X(0)+W(2)*t+X(0))
    res='?'
    for it in range(4000):
        cons=n0-len(s[3])
        if s[0]=='C' and all(d%2 for d in s[2]) and s[1]%6==0 and s[1]>=6:
            res='NEST at it=%d cons=%d/%d r=%d ds=%s'%(it,cons,xend,s[1],s[2]); break
        if cons>xend+2 and len(s[2])>=4: res='ok it=%d'%it; break
        try: s=macro4.step(s)
        except Exception as e: res='ERR %s'%e; break
    print(j,t,res)
