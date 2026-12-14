from tm import *
import sys
def parse_digits(t,lo,hi):
    s="".join(str(t.get(i,0)) for i in range(lo,hi+1)).strip("0")
    blocks=s.split("0")
    return blocks
def run_nest(r,ds,maxn=10**7):
    t=build(r,ds); m=TM(t,len(t),1); hi=m.p
    while m.n<maxn:
        if not m.step(): return ("HALT",m.n)
        if m.p>hi:
            hi=m.p
            if m.s==1:
                bl=parse_digits(m.t,min(m.t),m.p-1)
                return (m.n, bl)
    return ("TIMEOUT",)
def fmt(bl):
    out=["r%d"%len(bl[0])]
    for b in bl[1:-1]:
        L=len(b); out.append(str((L-2)//3) if L%3==2 else "?%d"%L)
    out.append("end"+str(len(bl[-1])))
    return " ".join(out)
if __name__=="__main__":
    r=int(sys.argv[1]); ds=list(map(int,sys.argv[2].split(',')))
    res=run_nest(r,ds)
    print(res[0], fmt(res[1]) if len(res)>1 else "")
