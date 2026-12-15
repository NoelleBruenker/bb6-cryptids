# fast proc: returns (T mod 2, inc, S1 summary) ; S1 as list of [digit,count] with counts capped at CAP (=infinite)
def fpar(S):
    CAP=len(S)+10
    t=0; inc=0; L=[]   # L: RLE of S1, front first
    def allones(): return all(d==1 for d,c in L)
    def push1(n=1):
        if L and L[0][0]==1: L[0][1]=min(L[0][1]+n,CAP)
        else: L.insert(0,[1,min(n,CAP)])
    def app1():
        if L and L[-1][0]==1: L[-1][1]=CAP
        else: L.append([1,CAP])
    for x in reversed(S):
        x2=x+inc
        if x2%2==1:
            if x2==1: push1()
            else: L.insert(0,[x2,1])
            inc=0
        elif x2==0:
            if allones(): t+=1; inc=2
            else:
                d=L[0][0]
                L[0][1]-=1
                if L[0][1]==0: L.pop(0)
                app1(); inc=2+d
        else:
            j=(x2-2)//2
            if allones():
                if j==0: push1() if L else L.append([1,1]); inc=3
                else:
                    if L: L[-1][1]=CAP
                    else: L.append([1,CAP])
                    L.insert(0,[2*j+1,1]); inc=1
            else:
                L.insert(0,[2*j+1,1]); app1(); inc=1
    return t%2,inc,L
if __name__=='__main__':
    import sys,random
    sys.path.insert(0,'/mnt/project-files/bb6/nested')
    from fastproc import fproc
    bad=0
    for _ in range(5000):
        S=[random.choice([0,0,0,1,1,2,3,4,5,6,7]) for _ in range(random.randint(1,8))]
        r=fproc(S); p=fpar(S)
        if r[0]%2!=p[0] or r[1]!=p[1]: bad+=1; print(S,r[0],r[1],p) if bad<5 else None
    print('bad',bad)
