import sys,math
def rule(a,b):
    if b>2*a+2: return (2*a+2,b-2*a-2)
    if b==1: return (2,2*a+2)
    if b==2: return None
    if b%2==0: k=b//2; v=6*a+2*k+2
    else: k=(b-1)//2; v=6*a+2*k+6
    return (v//4, v%4+1)
def lg(x):
    n=x.bit_length()
    if n<=53: return math.log2(x)
    return n-53+math.log2(x>>(n-53))
a,b=0,3;N=int(sys.argv[1]);R=[];P=0.0;n=0
while n<N:
    if b==1: R.append(lg(a))
    # chain shortcut: if b huge, do doubling steps fast (each step is a map step)
    r=rule(a,b)
    if r is None: print('HALT',n);break
    a,b=r;n+=1
print('map steps',n,'resets',len(R),'final log2A',R[-1])
d=[y-x for x,y in zip(R,R[1:])]
import statistics as st
for lo,hi in [(0,len(d)//4),(len(d)//4,len(d)//2),(len(d)//2,3*len(d)//4),(3*len(d)//4,len(d))]:
    s=d[lo:hi]; print(f'resets {lo}-{hi}: mean dlog2A {st.mean(s):.4f} sd {st.pstdev(s):.3f}')
print('min log2A after reset 50:',min(R[50:]))
