import random,sys
from sym import run_budget,norm
from tower import pow2
random.seed(int(sys.argv[1])); bad=0; tot=0
for it in range(int(sys.argv[2])):
    y=random.choice([3,5,7]); kind=random.choice(['B','C','E3'])
    big=random.choice([300,5000,pow2(3000)])
    if kind=='B': R=[[y,1],[1,big],[0,2*random.randint(1,3)],[1,random.randint(0,3)]]
    elif kind=='C': R=[[y,1],[1,big],[2,1],[1,random.randint(0,4)],[3,1],[1,random.randint(0,4)]]
    else: R=[[y,1],[1,random.randint(2,40)],[0,2*random.randint(0,2)+1],[1,big],[3,1],[1,random.randint(0,3)]]
    R=norm(R); r=99
    T1=pow2(random.randint(10,400))+random.randint(0,10**6); T2=pow2(random.randint(10,400))+random.randint(0,99)
    try:
        A=run_budget(r,R,T1+T2,max_ops=200000)
        B1=run_budget(r,R,T1,max_ops=200000)
        B2=run_budget(B1[0],B1[1],T2,max_ops=200000)
    except Exception as ex:
        print('ERR',kind,repr(ex)[:300]); bad+=1; continue
    tot+=1
    if A[3] or B1[3] or B2[3]: continue
    if (A[0],A[1])!=(B2[0],B2[1]): bad+=1; print('BAD',kind)
print('compose tot',tot,'bad',bad)
