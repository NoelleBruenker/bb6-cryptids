import random,sys
import msim2
from symmac import rule as srule, batch, normF
from sym import norm, flat
def tosym(s):
    ph,r,D,e,F=s; return (ph,r,norm([[d,1] for d in D]),e,normF([[t,1] for t in F]))
def fromsym(s):
    ph,r,R,e,F=s; return (ph,r,tuple(flat(R)),e,tuple(t for t,c in F for _ in range(c)))
if __name__=='__main__':
 random.seed(int(sys.argv[1])); bad=0; tot=0
 for it in range(int(sys.argv[2])):
     r=random.choice([3,6,9,12,18]); D=tuple(random.choice([0,1,1,1,2,3,5]) for _ in range(random.randint(0,8)))
     s=('Dp',r,D,('D',),())
     if random.random()<.5:
         s=('X',r,tuple(random.choice([1,1,1,3]) for _ in range(random.randint(1,6))),('X',random.choice([0,3])),tuple(random.choice([2,2,2,2,5,1]) for _ in range(random.randint(0,40)))+(1,))
     ss=tosym(s)
     for k in range(300):
         p=msim2.rule(s)
         q=srule(ss)
         tot+=1
         if (p is None)!=(q is None) or (p and (p[0]!=q[0] or fromsym(q[1])!=tuple(list(p[1][:2])+[tuple(p[1][2]),p[1][3],tuple(p[1][4])]))):
             bad+=1
             if bad<6: print('MISMATCH',s,'\n plain',p,'\n sym',q and (q[0],fromsym(q[1])))
             break
         if p is None: break
         s=p[1]; ss=q[1]
 print('tot',tot,'bad',bad)
 