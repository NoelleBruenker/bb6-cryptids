import sys,time,pickle; sys.set_int_max_str_digits(0)
from sym import step
from tower import isH
s=pickle.load(open('op52.pkl','rb'))
ph,r,R,e,F=s; W=F[0][1]-1; t=2*W
def sz(x): return ('H' if isH(x) else 'i%d'%x.bit_length())
def show(R): return ' '.join(f'{d}^{c if (not isH(c) and c<10**6) else sz(c)}' for d,c in R)
used=0; ops=0; t0=time.time()
while used<t and time.time()-t0<60:
    x=step(r,R)
    if x is None: print('BIG'); break
    if x[2]<=t-used: r,R,s_=x; used+=s_; ops+=1; continue
    print('OVERSHOOT at ops',ops,'law cost',sz(x[2]),'remaining',sz(t-used))
    print('  state:',show(R)[:400])
    print('  after:',show(x[1])[:400])
    # single step and continue to see subsequent overshoots
    x=step(r,R,accel=False); r,R,s_=x; used+=s_; ops+=1
    if ops>40: break
