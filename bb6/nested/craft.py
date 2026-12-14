import sys
from msim import rule
def phi(D):
    for d in reversed(D):
        if d!=1: return 1 if d==0 else 0
    return 0
def go(s,lim=400000):
    inv=0
    for k in range(lim):
        p=rule(s)
        if p is None: return ('NONE',k,s[0],s[1],s[2][:12],s[3][:12],s[4][:8],'inv',inv)
        if s[0]=='Y' and phi(s[2])==0: inv+=1
        s=p[1]
        if s[0] in('Dp','Q') and not s[4] and s[3]=='': return ('OUT',k,'inv',inv)
    return ('LONG',inv)
if __name__=="__main__":
 for r in [6,12,18,24]:
    for D in [(1,),(1,1),(3,),(1,1,1,1),(5,1,3)]:
      for F in [(1,1),(1,2,1),(1,2,2,2,1),(1,5,2,1),(1,1,2,1)]:
          print(r,D,F,go(('X',r,D,'10',F)))
  