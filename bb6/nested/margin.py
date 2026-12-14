import sys,random
from collections import Counter
from msim2 import rule
def parks(F): return sum(1 for t in F if not (isinstance(t,int) and t%3==2))
def frame_len(F):
    n=0
    for t in F:
        if isinstance(t,int) and t%3==2: n+=1
        else: break
    return n
def words_to_overflow(s,cap=10**5):
    """run inner state s (just after a depth-2 nest) with its frame made infinite (repeat frame words); count words eaten before a bigend"""
    ph,r,D,e,F=s
    fl=frame_len(F); fw=list(F[:fl]) or [2]
    inf=tuple((fw*(cap//len(fw)+2))[:cap])+(1,)
    s=(ph,r,D,e,inf); eaten=0
    for k in range(4*cap):
        p=rule(s)
        if p is None: return None
        if p[0] in('N','C9'): return eaten
        if p[0]=='X' : eaten+=1
        s=p[1]
    return 'cap'
random.seed(int(sys.argv[1])); C=Counter(); worst=[]
mix=eval(sys.argv[4])
for it in range(int(sys.argv[2])):
    r=random.choice([6,12,18,24,30]); n=random.randint(2,int(sys.argv[3]))
    s=('Dp',r,tuple([random.choice(mix) for _ in range(n)]),('D',),())
    for k in range(10**6):
        p=rule(s)
        if p is None: break
        ph,r_,D,e,F=s
        if p[0]=='N' and ph!='Dp' and parks(F)==1:
            t=p[1]; f=frame_len(t[4]); g=words_to_overflow(t)
            C['n']+=1
            worst.append((g if isinstance(g,int) else 10**9)-f)
            if len(worst)<6 or len(D)>12 or worst[-1]<6: print('depth2 nest r',r_,'lenD',len(D),'frame',f,'words-to-overflow',g,'D',D[:50],'frame words',t[4][:f][:30],flush=True)
        s=p[1]
        if s[0] in('Dp','Q') and not s[4] and s[3] in (('D',),('Q',)) and k>0: break
print(dict(C),'min margin',min(worst) if worst else None, sorted(worst)[:10])
