"""Exact T (proved closed form, proof_T.md) on run-length lists, counts may be tower numbers."""
from tower import pow2, isH
def _p2(n): return pow2(n) if (isH(n) or n>=64) else 1<<n
def trans(st,x):
    k=x//2
    if st=='E':
        if x==1: return 'E',1,0
        if x==0: return 'Z',1,0
        if x%2==0: return 'W',_p2(k-1),0
        return 'Z',_p2(k),-_p2(k)
    if st=='Z':
        if x%2==0: return 'W',_p2(k),1
        return 'Z',_p2(k+1),1-_p2(k+1)
    if x%2==0: return 'Z',_p2(k+1),2-_p2(k+1)
    return 'W',_p2(k+1),2
def Phi(R):
    st='E'; a=1; b=0
    for d,m in reversed(R):
        if d==1:
            if st=='E': continue
            P=_p2(m)
            if st=='Z': mm,cc=P,1-P
            else: mm,cc=P,2*P-2
            a,b=a*mm,a*cc+b; continue
        if isH(m) or m>4096: return None
        for _ in range(m):
            st,mm,cc=trans(st,d); a,b=a*mm,a*cc+b
    return a*{'E':0,'Z':1,'W':2}[st]+b
