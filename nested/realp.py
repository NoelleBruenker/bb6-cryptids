import pickle
from pp import run
s=pickle.load(open('s5402.pkl','rb'))
D0=s[2]; ks=[(d-1)//2 for d in D0]
R=run(3,ks)
print('depth1',R['ph'],'r',R['r'],'|D|',len(R['D']),'cycles',R['c'],'of',len(ks),'D',''.join(map(str,R['D']))[:80])
if R['ph']!='end' and R['r']%6==0:
    J=(R['r']-6)//6; ks2=[(d-1)//2 for d in R['D']]
    R2=run(2*J+1,ks2)
    print('depth2',R2['ph'],'r',R2['r'],'|D|',len(R2['D']),'cycles',R2['c'],'of',len(ks2))
