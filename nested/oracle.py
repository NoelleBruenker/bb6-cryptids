from tm import *
from det import detect
from ms import mstate
STATE={'X':4,'Y':5,'Dp':3,'Q':1}
LT={'X':'011','Y':'01110','Dp':'0111','Q':'01111'}
def encode(r,ds,ph,pre,fuel):
    left='1'*r+''.join('0'+'1'*(3*d+2) for d in ds)+LT[ph]
    right=pre+''.join('00'+'10'*m for m in fuel)+'0000'
    if ph=='Q': right='0'+right if not right.startswith('0') else right
    t=[int(c) for c in left+right]
    return t,len(left),STATE[ph]
def oracle(r,ds,ph,pre,fuel,maxn=10**7):
    t,p,s=encode(r,ds,ph,pre,fuel)
    m=TM(t,p,s)
    # sanity: re-parse start
    st0=mstate(m,ph)
    lastmv=1; first=True
    while m.n<maxn:
        if not first:
            d=detect(m,lastmv)
            if d: return st0,mstate(m,d),m.n
        first=False
        b=m.t.get(m.p,0); x=T[(m.s,b)]
        if x is None: return st0,'HALT',m.n
        w,mv,ns=x; m.t[m.p]=w; m.p+=mv; m.s=ns; m.n+=1; lastmv=mv
    return st0,'TIMEOUT',m.n
if __name__=='__main__':
    print(oracle(3,[0,2,1],'X','10',[2,2,1]))
    print(oracle(3,[1,0,1,1],'Y','010',[2,2,1]))
    print(oracle(3,[0,2,1],'Dp','',[]))
    print(oracle(3,[0,2,1],'Q','',[]))
