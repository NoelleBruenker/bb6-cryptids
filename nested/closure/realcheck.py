# Cross-check against the real run: macro-simulate M1 from the blank tape (C(3,[],'')) and, at every C state, test whether its
# front (first 4 runs, sizes >= 9 reduced by 3 until < 9 per the periodicity check) is in the closed set. Track windows:
# a window opens at each nest into Yg(3,[0]^(2j+1), ...) and closes when L >= 4 and the buried X is consumed (approx: L>=4 and the
# tape front is no longer the X-front created by the nest). Report fronts outside the set that occur outside windows.
import pickle,collections,sys
import frontclose as fc
fc.K=4
from full import fstep
seen=pickle.load(open('extra_seeds_fixed.pkl','rb'))
def red(fr): return tuple((t,k if t!='A' else (k if k<9 else 6+(k-6)%3)) for t,k in fr)
S=set(red(f) for f in seen)
st=('C',3,[],''); N=int(sys.argv[1])
C=collections.Counter(); ex=[]; inwin=False; nC=0
for it in range(N):
    nx=fstep(st)
    if st[0]=='C' and nx[0]=='Yg' and nx[1]==3 and all(d==0 for d in nx[2]): inwin=True; C['nest']+=1; lev_len=len(nx[2])
    if nx[0]=='C':
        nC+=1
        T=nx[3]
        if inwin and len(nx[2])>=4 and not T.startswith(fc.X) : inwin=False
        fr=red(fc.front_of(T))
        if fr in S: C['in']+=1
        elif inwin: C['out_inwin']+=1
        else:
            C['OUT']+=1
            if len(ex)<10: ex.append((it,nx[1],nx[2][-5:],len(nx[2]),T[:30],fr))
    st=nx
print(N,'macro steps',nC,'C states',dict(C)); 
for e in ex: print(e)
print('final L',len(st[2]),'T len',len(st[3]))
