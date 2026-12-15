import collections,re,sys,time
from s2 import tok
from macro import step
def tc(t):
    if t=='X': return 'X'
    if t[0]=='?': return '?'
    n=int(t[1:]); return t[0]+('1' if n%3==1 else '2' if n%3==2 else '0')
I=re.compile(r'(?:(?:W2)*W1)*E$')
def gram_ok(T):
    if T.startswith('0010110'):
        mm=re.match(r'0010110((?:10)*)',T); tk=['X']+(tok(T[mm.end():].rstrip('0')+'0') if T[mm.end():].strip('0') else [])
    else: tk=tok(T.rstrip('0')+'0')
    cls=[tc(t) for t in tk]
    f=cls[0]; i=1
    if cls[0]=='W2' and len(cls)>1 and cls[1][0]=='H': f='W2H'+cls[1][1]; i=2
    s=''.join(cls[i:])+'E'
    if f=='X' or f=='W1': return bool(I.match(s)),f
    if f=='W2': return s=='E' or bool(I.match(s)),f   # rough
    if f.startswith('W2H'): return bool(I.match(s)),f
    if f=='W0': return bool(re.match(r'W1E$',s) or re.match(r'W2'+I.pattern,s)),f
    return False,f
r=int(sys.argv[1]); ds=eval(sys.argv[2]); N=int(sys.argv[3])
st=('P',r,ds,''); bad=collections.Counter(); good=0; rs=collections.Counter(); t0=time.time(); ex={}
for it in range(N):
    if st[0]=='C':
        ok,f=gram_ok(st[3])
        if ok: good+=1
        else:
            bad[f]+=1; ex.setdefault(f,st[3][:80])
    rs[st[1]]+=1
    st=step(st)
    if st is None: print('STEP NONE at',it); break
print('steps',it+1,'C ok',good,'bad',dict(bad),'time',round(time.time()-t0))
print('r values',sorted(rs.items())[:30])
for k,v in ex.items(): print(k,v)
