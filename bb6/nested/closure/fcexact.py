# Closure check with the tape END made exact: T = front + 0..2 words + W1, then blanks (the real right end of M1's tape
# is always a word followed by blank cells; P rule gives C(.., '0010')). No truncation: every C->C transition is run to the
# next C exactly. Reports fronts not in the closed set, halts, digit-editing gaps, non-S1 outputs.
import collections,pickle,sys
import frontclose as fc
fc.K=4
from macro import step,Gap,cfg
import full
from multiprocessing import Pool
X=fc.X
seen=pickle.load(open('extra_seeds_fixed.pkl','rb'))
def job(f):
    res=collections.Counter(); newf=set(); ex={}
    fs=fc.unruns(f)
    for cont in fc.CONT:
        T=fs+cont
        for r0,tl in fc.TAILS:
            st=('C',r0,list(tl),T)
            for it in range(2000):
                if st[0]=='C' and st[3].startswith(X) and all(d%2 for d in st[2]) and st[1]%6==0: res['XNEST']+=1; break
                try: nx=step(st)
                except Gap:
                    try: nx=full.tm_to_C(cfg(*st),maxs=20000)
                    except full.Halt: res['HALT']+=1; ex.setdefault('HALT',(r0,tl,T)); break
                    if nx is None: res['noC']+=1; break
                    if nx[2][:len(st[2])]!=st[2] and st[0]!='Q': res['gapMOD']+=1; ex.setdefault('gapMOD',(st[0],st[3][:16],f))
                except Exception as e: res['EXC']+=1; ex.setdefault('EXC',(T,repr(e)[:60])); break
                if nx[0]=='C' and it>0:
                    T2=nx[3].rstrip('0')+'0'; b=T2[7:] if T2.startswith(X) else T2
                    if '11' in b: res['notS1']+=1; ex.setdefault('notS1',(st[3][:16],nx[3][:16],f))
                    fr=fc.front_of(nx[3])
                    if all(k<=fc.CAP for t,k in fr):
                        if fr not in seen: newf.add(fr); ex.setdefault(('NEWF',fr),(f,T[:60],r0,tl,repr(nx[3][:60]),st[0]))
                    else: res['capped']+=1
                    res['C']+=1; res['endreach' if len(st[3].strip('0'))==0 or st[0] in ('Q','P') else 'mid']+=1; break
                st=nx
            else: res['long']+=1
    return f,newf,res,ex
if __name__=='__main__':
    R=collections.Counter(); NEW=collections.Counter(); E={}
    with Pool(4) as p:
        for f,nf,r,e in p.imap_unordered(job,sorted(seen),chunksize=2):
            R.update(r); NEW.update(nf)
            for k,v in e.items(): E.setdefault(k,v)
    print(dict(R)); print('NEW',len(NEW),sorted(NEW)[:20])
    for k,v in E.items(): print(k,v)
