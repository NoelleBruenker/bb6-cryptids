import sys,threading,random
sys.setrecursionlimit(10**6); threading.stack_size(512*1024*1024)
from memo import proc
def main():
    random.seed(7); bad=0; tot=0; ex=[]
    for it in range(80):
        P=tuple(random.choice([0,0,1,2,3]) for _ in range(random.randint(0,2)))
        Q=tuple(random.choice([0,0,1,1,2,3,4]) for _ in range(random.randint(1,3)))
        if all(q%2 for q in Q) : continue
        ts=[]
        for n in range(0,5):
            t=proc(P+(1,)*n+Q)[0]
            if t>10**7: break
            ts.append(t)
        if len(ts)<4: continue
        k=[ts[i+1]-2*ts[i] for i in range(len(ts)-1)]
        tot+=1
        if len(set(k[1:]))>1: bad+=1; ex.append((P,Q,ts))
    print('tot',tot,'non-affine',bad); [print(e) for e in ex[:8]]
th=threading.Thread(target=main); th.start(); th.join()
