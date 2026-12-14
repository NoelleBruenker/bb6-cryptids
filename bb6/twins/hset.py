# Exact reformulation: odd-fuel epochs can't halt (w parity is invariant in the core, halting needs w=0 at even b).
# An even epoch only starts from a cycle start D(0,2k+1,1). Which k lead to halting before fuel parity flips back to odd?
import sys; sys.path.insert(0,'.')
from tm import rules1,rules2
def halts_from(rule,k,lim=10**6):
    c=(0,2*k+1,1)
    for _ in range(lim):
        a,b,w=c
        if a>=1 and w>=2:
            m=min(a,w//2); c=(a-m,b+4*m,w-2*m); continue
        c=rule(*c)
        if c=='halt': return True
        if c[2]%2==1: return False
    raise Exception('lim')
for name,rule,f in (('M1',rules1,lambda n:6*2**n-n-7),('M2',rules2,lambda n:10*2**n-n-8)):
    H=[k for k in range(0,30000) if halts_from(rule,k)]
    F=sorted(set(f(n) for n in range(0,18) if 0<=f(n)<30000))
    print(name,'halting k:',H); print('   formula :',F, 'extra in H:',sorted(set(H)-set(F)),'missing:',sorted(set(F)-set(H)))
