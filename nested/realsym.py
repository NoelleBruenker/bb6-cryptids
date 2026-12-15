import sys; sys.set_int_max_str_digits(0)
import pickle,sys,time
from symmac import rule, batch
from sym import norm
from toploop import sh
r,R=pickle.load(open('toploop.pkl','rb'))
s=('Dp',r,R,('D',),[])
def fsh(F): return ' '.join((f'{t}' if T else str(t))+(f'^{c}' if c<10**6 else f'^({c.desc() if hasattr(c,"desc") else "~2^%d"%c.bit_length()})') for t,c in F for T in [isinstance(t,int)])[:300]
t0=time.time(); macro=0; ops=0; tags={}
while time.time()-t0<float(sys.argv[1]):
    try: b=batch(s)
    except TimeoutError as e: print('BATCH TIMEOUT',str(e)[:300]); break
    if b: tag,s2,u=b; macro+=u
    else:
        p=rule(s)
        if p is None: print('NONE',s[0],s[1],sh(s[2])[:200],s[3],fsh(s[4])); break
        tag,s2=p; macro+=1
    ops+=1; tags[tag]=tags.get(tag,0)+1
    if tag in ('N','C9','YLEFT','Q1','YE','Y0end') or (tag=='Y0'):
        ph,rr,RR,e,F=s
        print(f'op {ops} macro~{macro.desc() if hasattr(macro,'desc') else '2^%d'%macro.bit_length()} {tag} from {ph} r={rr} e={e} D={sh(RR)[:200]} | F={fsh(F)[:200]}',flush=True)
    s=s2
    if ops%2000==0: print('..ops',ops,'tag',tag,s[0],s[1],'runsD',len(s[2]),'runsF',len(s[4]),s[3],flush=True)
print('ops',ops,tags)
pickle.dump(s,open('realsym_end.pkl','wb'))
