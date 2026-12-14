import pickle
from pp import run
from msim import cstep
s=pickle.load(open('s5402.pkl','rb'))
ks=[(d-1)//2 for d in s[2]]
R=run(3,ks); r=R['r']; D=list(R['D'])
print('depth1 end',r,len(D),''.join(map(str,D[:20])),''.join(map(str,D[-20:])))
D=D[:-1]+[D[-1]+1,0]
def show(D):
    # find rightmost even index
    i=max([k for k,d in enumerate(D) if d%2==0],default=-1)
    return f'|D|={len(D)} rightmost-even@{i} head={"".join(map(str,D[:12]))} around={"".join(map(str,D[max(0,i-6):i+6]))}'
t=0
for t in range(1,4001):
    r,D=cstep(r,D); D=list(D)
    if t<30 or t%500==0: print(t,r,show(D))
