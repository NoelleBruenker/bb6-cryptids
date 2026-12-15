import sys
sys.path.insert(0,'/mnt/project-files/bb6/nested/closure')
import full
W=lambda n:'00'+'10'*n; X=lambda j:'0010110'+'10'*j; H=lambda p:'0'+'10'*p
def run(ds,T,N=400,show=False):
    s=('C',3,ds,T); inph=False
    for it in range(N):
        nx=full.fstep(s)
        if s[0]=='C':
            if not inph:
                if s[1]%6==3 and nx[1]%6==0: inph=True
                else: return 'noflip'
            else:
                if s[3].startswith('0010110') and s[2] and all(d%2 for d in s[2]) and s[1]%6==0: return 'XNEST'
                if nx[0]=='Yg': return 'nest@'+s[3][:12]
        if show: print(s[0],s[1],s[2][-8:],s[3][:30])
        s=nx
    return 'timeout'
import itertools
cnt={}
for b in (2,4):
  for q in range(0,4):
    for toks in itertools.product(['W1','W2','W4','H2','H1','W5','X0'],repeat=4):
        T=W(1)+''.join({'W1':W(1),'W2':W(2),'W4':W(4),'W5':W(5),'H2':H(2),'H1':H(1),'X0':X(0)}[t] for t in toks)+W(2)*3+W(1)
        r=run([b]+[1]*q,T)
        cnt[r[:5]]=cnt.get(r[:5],0)+1
        if r=='XNEST' and cnt[r]<=5: print('XNEST',b,q,toks)
print(cnt)
