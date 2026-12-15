import pickle,sys
from msim2 import rule
from sym import step,norm
s=pickle.load(open('s5402.pkl','rb'))
k=0
while True:
    p=rule(s); k+=1
    tag,s=p
    if s[0]=='Dp' and s[3]==('D',) and not s[4] and k>1: break
print('top-level resumes after',k,'macro steps: r',s[1],'|D|',len(s[2]))
pickle.dump(s,open('s_top2.pkl','wb'))
R=norm([[d,1] for d in s[2]]); r=s[1]; T=0; n=0
while True:
    x=step(r,R)
    if x is None: break
    r,R,t=x; T+=t; n+=1
    if n%2000==0: print('ops',n,'r',r,'runs',len(R),'log2T',T.bit_length(),flush=True)
print('BIGEND r',r,'runs',len(R),'log2 steps',T.bit_length())
pickle.dump((r,R,T),open('nest3.pkl','wb'))
def sh(R): return ' '.join(f'{d}^{c}' if c<10**6 else f'{d}^(~2^{c.bit_length()})' for d,c in R)
print(sh(R)[:3000])
