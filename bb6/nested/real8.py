import sys,time,pickle,threading; sys.set_int_max_str_digits(0); sys.setrecursionlimit(1000000); threading.stack_size(1<<29)
from symmac import rule,batch
from tower import isH
def sz(x):
    if isH(x):
        e,c=x.t[0]; return 'T(%s)'%('2^'+sz(e) if True else '')
    return str(x) if x<10**6 else 'i%d'%x.bit_length()
def show(R): return ' '.join(f'{d if not isH(d) else "H"}^{sz(c)}' for d,c in R)
def main():
    s=pickle.load(open('op26.pkl','rb'))    
    t0=time.time(); ops=0
    while time.time()-t0<float(sys.argv[1]):
        t1=time.time()
        try: b=batch(s)
        except Exception as ex:
            import traceback; traceback.print_exc(limit=-8); print('BATCH ERR',repr(ex)[:400]); break
        if b: tag,s2,u=b
        else:
            p=rule(s)
            if p is None: print('NONE',s[0],s[1],s[3],show(s[2])[:300]); break
            tag,s2=p
        ops+=1
        ph,r,R,e,F=s
        if tag in('N','C9','YLEFT','Q1','YE','Y0end','Y0') or time.time()-t1>5:
            print(f'op {ops} {tag} from {ph} r={r} e={e} D={show(R)[:400]} | F={show(F)[:200]} ({time.time()-t1:.1f}s)',flush=True)
        s=s2
    pickle.dump(s,open('real8_end.pkl','wb'))
    print('stopped at op',ops,s[0],s[1],s[3])
    
th=threading.Thread(target=main); th.start(); th.join()
