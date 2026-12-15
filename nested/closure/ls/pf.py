import sys,random
sys.path.insert(0,'/mnt/project-files/bb6/nested')
from fastproc import fproc
def par(S):
    # parity via recursion, counting x2==0 & S1 all ones events
    if not S: return (0,0,[],0)
    t1,i1,S1,c=par(S[1:]); x2=S[0]+i1
    r=fproc(S)
    allone=all(d==1 for d in S1)
    return (r[0],r[1],list(r[2]),c+(1 if x2==0 and allone else 0))
bad=0
for _ in range(3000):
    S=[random.choice([0,0,0,1,1,2,3,4,5]) for _ in range(random.randint(1,9))]
    t,i,F,c=par(S)
    if t%2!=c%2: bad+=1; print(S,t,c)
print('bad',bad)
