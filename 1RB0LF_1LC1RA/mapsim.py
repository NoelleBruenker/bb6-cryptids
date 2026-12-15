import sys,math
sys.set_int_max_str_digits(0)
def rule(a,b):
    if b>2*a+2: return (2*a+2,b-2*a-2)
    if b==1: return (2,2*a+2)
    if b==2: return None
    if b%2==0: k=b//2; v=6*a+2*k+2
    else: k=(b-1)//2; v=6*a+2*k+6
    return (v//4, v%4+1)
a,b=0,3
N=int(sys.argv[1])
chains=[]  # at each chain end: (step, log2 a, b, b parity even?)
resets=[]
prev_doubling=False
bvals={}
for n in range(N):
    r=rule(a,b)
    if r is None: print('HALT at map step',n,a,b); break
    doubling = b>2*a+2
    if prev_doubling and not doubling:
        chains.append((n,a.bit_length(),b))
    if b==1: resets.append((n,a.bit_length()))
    prev_doubling=doubling
    if b<=4: bvals[b]=bvals.get(b,0)+1
    a,b=r
print('steps',N,'final log2 a',a.bit_length(),'resets',len(resets),'chain ends',len(chains))
print('b histogram (b<=4 at step)',bvals)
# halting heuristic: at chain end, b_end even uniform in [2,2a+2] -> P(b=2)=1/(a+1); include only chains whose b was even
ev=[c for c in chains if c[2]%2==0]
print('chain ends with even b',len(ev))
print('first resets',resets[:15])
print('last resets',resets[-5:])
# growth of log2 a per reset
import statistics
lg=[r[1] for r in resets]
d=[y-x for x,y in zip(lg,lg[1:])]
print('mean dlog2a per reset',statistics.mean(d[len(d)//2:]) if d else None, 'min',min(d) if d else None)
# smallest chain-end a after first few
print('chain ends (log2 a, b) first 15', [(c[1],c[2]) for c in chains[:15]])
