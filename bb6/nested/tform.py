"""Closed form for T (counter steps until all digits odd, absorbing left) via a 3-state weighted automaton read right to left.
F_E(P)=T(P), F_Z(P)=T(P 0), F_W(P)=T(P 2)."""
def T(S):
    st='E'; a=1; b=0      # T(S) = a*F_st(prefix) + b
    for x in reversed(S):
        k=x//2
        if st=='E':
            if x==1: continue
            if x==0: st='Z'; m,c=1,0
            elif x%2==0: st='W'; m,c=2**(k-1),0
            else: st='Z'; m,c=2**k,-2**k
        elif st=='Z':
            if x%2==0: st='W'; m,c=2**k,1
            else: st='Z'; m,c=2**(k+1),-(2**(k+1)-1)
        else:
            if x%2==0: st='Z'; m,c=2**(k+1),-(2**(k+1)-2)
            else: st='W'; m,c=2**(k+1),2
        a,b=a*m,a*c+b
    base={'E':0,'Z':1,'W':2}[st]
    return a*base+b
if __name__=='__main__':
    import sys,threading,random
    sys.setrecursionlimit(10**6); threading.stack_size(1<<28)
    def main():
        from memo import proc
        random.seed(int(sys.argv[1]) if len(sys.argv)>1 else 1); bad=0; tot=0
        for it in range(1500):
            S=tuple(random.choice([0,0,1,1,1,2,3,4,5,6,7]) for _ in range(random.randint(0,6)))
            if T(S)>20000: continue
            t=proc(S)[0]; tot+=1
            if t!=T(S):
                bad+=1
                if bad<6: print('BAD',S,t,T(S))
        print('tot',tot,'bad',bad)
    th=threading.Thread(target=main); th.start(); th.join()
