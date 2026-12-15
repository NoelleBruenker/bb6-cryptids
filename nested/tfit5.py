import sys,threading,random
sys.setrecursionlimit(10**6); threading.stack_size(512*1024*1024)
from memo import proc
def main():
    random.seed(3)
    Qs=[(2,),(0,),(4,),(0,1),(2,1),(0,0),(1,0),(2,2),(3,0),(0,3),(1,2),(0,1,1),(2,1,1),(1,1,0),(0,2),(4,1)]
    for Q in Qs:
        cs=set(); res=set()
        for P in [(),(0,),(1,),(2,),(3,),(0,0),(1,0),(2,1),(3,3),(0,2)]:
            t0=proc(P+Q)[0]; t1=proc(P+(1,)+Q)[0]; t2=proc(P+(1,1)+Q)[0]
            c=t1-2*t0; cs.add(c); res.add(t2-(t0+c)*4+c)
        print(Q,'c',sorted(cs),'resid',sorted(res),'T(Q)',proc(Q)[0], 'inc', proc(Q)[1],flush=True)
th=threading.Thread(target=main); th.start(); th.join()
