import importlib.util,sys
sys.argv=['x','0']
exec(open('sim.py').read().split('N=int')[0])
def run(a,b,maxs=10**7):
    L=20000;tape=[0]*L;h=L//2
    for i in range(a): tape[h+2*i]=1
    for j in range(b): tape[h+2*a+j]=1
    st=4;LO=HI=h+2*a+b;LO=h
    for step in range(maxs):
        if step>0 and st==4 and not any(tape[LO:h]):
            seg=''.join(map(str,tape[h:HI+1])).rstrip('0');i=0;A=0
            while seg[i:i+2]=='10':A+=1;i+=2
            r=seg[i:]
            if r and set(r)=={'1'}: return (A,len(r))
        t=tr[(st,tape[h])]
        if t is None: return 'halt'
        tape[h],d,st=t;h+=d;LO=min(LO,h);HI=max(HI,h)
bad=0;n=0
for a in range(0,40):
    for b in range(1,4*a+12):
        exp=rule(a,b) if not(a==0 and b<=2*a+2 and b not in(1,2)) else None
        if exp is None: continue
        got=run(a,b); n+=1
        if got!=exp and not (exp!='halt' and exp[0]==0 and rule(*exp)==rule(*got) if got!='halt' and isinstance(exp,tuple) else False):
            # allow C(a,1)->C(0,2a+4)->C(2,2a+2)
            if not(isinstance(got,tuple) and got[0]==0 and run(*got)==exp):
                bad+=1; print('BAD',a,b,exp,got)
print('checked',n,'bad',bad)
