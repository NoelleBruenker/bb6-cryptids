from oracle import oracle
from ms import right_parse
def tstr(toks):
    s=''
    for t in toks:
        if t[0]=='w': s+='00'+'10'*t[1]
        elif t[0]=='J': s+=('0010110'+'10'*t[1]) if t[1]>=0 else '00101'
    return s
def run(r,D,ph,pre,toks):
    a,b,n=oracle(r,D,ph,pre+tstr(toks),[])
    if isinstance(b,str): return b
    return (b[0],b[1],b[2],b[4],b[5],n)
