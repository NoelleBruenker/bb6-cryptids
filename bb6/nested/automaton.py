import sys,threading,itertools
sys.setrecursionlimit(10**6); threading.stack_size(1<<28)
from memo import proc
from fractions import Fraction
Ys={'one':(1,),'zero':(0,),'two':(2,)}
def main():
    Ps=[()]+[p for L in (1,2) for p in itertools.product(range(5),repeat=L)]
    base={k:[proc(P+Y)[0] for P in Ps] for k,Y in Ys.items()}
    for k,Y in Ys.items():
        for x in range(0,9):
            X=(x,)+Y
            v=[proc(P+X)[0] for P in Ps]
            found=[]
            for k2,b in base.items():
                pts=list(zip(b,v)); s=None
                for (x0,y0) in pts:
                    for (x1,y1) in pts:
                        if x1!=x0: s=Fraction(y1-y0,x1-x0); break
                    if s is not None: break
                if s is None:
                    if len(set(v))==1: found.append((k2,0,v[0]))
                    continue
                t=pts[0][1]-s*pts[0][0]
                if all(y==s*x_+t for x_,y in pts): found.append((k2,str(s),str(t)))
            print(f'{k:4} x={x}: T(P {x} {Y}) =',found)
th=threading.Thread(target=main); th.start(); th.join()
