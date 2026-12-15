import sys,threading,random
sys.setrecursionlimit(10**6); threading.stack_size(512*1024*1024)
from memo import proc
def main():
    random.seed(5); bad=0; tot=0
    for it in range(120):
        P=tuple(random.choice([0,0,1,1,2,3,4,5]) for _ in range(random.randint(0,4)))
        for last in (2,4,6,8,0):
            base=proc(P+(last,))[0]
            if base>800: continue
            for n in range(1,6):
                t=proc(P+(1,)*n+(last,))[0]; tot+=1
                c=2**(last//2) if last else -1
                if t!=(base+c)*2**n-c: bad+=1

                if t!=(base+c)*2**n-c and bad<6: print('bad',P,n,last,base,t)
    print('tot',tot,'bad',bad)
th=threading.Thread(target=main); th.start(); th.join()
