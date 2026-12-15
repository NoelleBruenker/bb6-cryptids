from conc import *
import sys
pad=60
def det(t,p,q):
    c=lambda a,b:''.join(str(t[i]) for i in range(p+a,p+b))
    b=t[p]
    if q=='F' and b==0 and c(-5,0)=='01110': return 'Y'
    if q=='E' and b==1 and c(-3,0)=='011' and t[p+1]==0: return 'X'
    if q=='D' and b==0 and c(-4,0)=='0111': return 'Dp'
    if q=='B' and b==0 and c(-2,0)=='01' and c(-3,-2)=='0' and c(1,4)=='000': return 'P'
    if q=='B' and b==0 and c(-5,0)=='01111' and c(1,4)=='000': return 'Q'
    return None
def go(T,words):
    s='1 1 1 0 1 1 1 1 1 0 1 1 1 1 1 1 1 1 0 1 1 1 A> '+T+' '+' '.join('0 0 '+'1 0 '*m for m in words)
    left,_,right=parse(s); h=pad+len(left)
    tape=[0]*pad+left+right+[0]*pad; pos=h; st='A'; k=0; last=None
    while k<3000:
        if k>0 and last==1:
            d=det(tape,pos,st)
            if d: return k,d,''.join(map(str,tape[h-3:pos])),''.join(map(str,tape[pos:pos+30]))
        a=T_[(st,tape[pos])]; w,dd,ns=a; tape[pos]=w; pos+=1 if dd=='R' else -1; st=ns; k+=1; last=1 if dd=='R' else -1
    return None
T_=T
for name,Tp in [('Dp','0 0 1 0'),('Y','0 0 1 0 1 1 0'),('Y0','0 0 1 0 1 0 0'),('X','0 0 1 0')]:
    for words in [[2],[1],[3],[4],[5],[6],[2,2],[1,2],[3,2]]:
        print(name,words,go(Tp,words+[2,2]))
