import pickle,sys,time
from pp import run
from msim import cstep
s=pickle.load(open('s5402.pkl','rb'))
ks=[(d-1)//2 for d in s[2]]
R=run(3,ks); r=R['r']; D=list(R['D'])
D=D[:-1]+[D[-1]+1,0]  # crude Q step (approx)
t=0; t0=time.time(); lastr=None
while True:
    c=cstep(r,D)
    if c is None: print('BIGEND t',t,'r',r,'|D|',len(D),'D',''.join(map(str,D))[:100]); break
    r,D=c; D=list(D); t+=1
    if r!=lastr: print('t',t,'r',r,'|D|',len(D),'pre',''.join(map(str,D))[:40],flush=True); lastr=r
    if time.time()-t0>100: print('timeout t',t,'r',r,'|D|',len(D)); break
