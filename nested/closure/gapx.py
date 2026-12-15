import sys,collections,random,re
import full
from macro import step, Gap, cfg
from fz import TR
from lenev import W
DG=r'(?:0(?:111)*11)'
R=collections.Counter(); EXT=collections.defaultdict(lambda:[-1,-1,-1]); EX={}
def raw_ext(c):
    L,s,Rr=c; tape=list(L+Rr+'0'*200); pos=len(L); st=s; mn=pos; mx=pos; base=len(L)
    for n in range(1,2_000_000):
        if pos>=len(tape)-3: tape+=['0']*64
        b=int(tape[pos]); tr=TR[st,b]
        if tr is None: return None
        w,d,ns=tr; tape[pos]=str(w); pos+=d; st=ns; mn=min(mn,pos); mx=max(mx,pos)
        if st=='D' and tape[pos]=='0':
            left=''.join(tape[:pos]).lstrip('0')
            m=re.fullmatch(r'(1+?)('+DG+r'*)',left)
            if m and len(m.group(1))%3==0: return base-mn, mx-base, n
    return None
def run(st,N):
    for it in range(N):
        try: nx=step(st)
        except Gap as g:
            c=cfg(*st); e=raw_ext(c); nx=full.tm_to_C(c)
            if nx is None or e is None: return
            k=(st[0],str(g)[:12]); R[k]+=1
            E=EXT[k]
            for i in range(3):
                if e[i]>E[i]: E[i]=e[i]; EX[(k,i)]=(st[2][-5:],st[3][:30],e)
        st=nx
random.seed(9)
for _ in range(80):
    ds=[random.choice([1,1,1,3,3,5,7,9]) for _ in range(random.randint(1,40))]
    try: run(('P',random.choice([6,9,12,15,18,24,30]),ds,''),5000)
    except Exception as e: pass
for j in (0,1):
  for h in range(16):
    for ws in [(),(1,),(2,),(1,2),(2,1),(3,1),(1,1,1),(5,2),(-1,1),(1,-2,2),(4,4),(7,1,2)]:
      pre='0010110'+'10'*h+''.join(W(n) if n>0 else '0010110'+'10'*(-n-1) for n in ws)+W(1)*4
      try: run(('C',3,[0]*(2*j+1),pre),60)
      except Exception: pass
for k,v in sorted(R.items()):
    print(k,v,'maxleft',EXT[k][0],'maxright',EXT[k][1],'maxsteps',EXT[k][2]); print('   ',EX[(k,0)]); print('   ',EX[(k,1)])
