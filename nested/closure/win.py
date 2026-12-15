import sys,pickle,threading; sys.setrecursionlimit(10**6); threading.stack_size(1<<29); sys.set_int_max_str_digits(0)
exec(open('hc2.py').read().split("import cyc")[0])
import symmac
from symmac import rule,batch
def main():
    d=pickle.load(open('marg5_1_2_2_2.pkl','rb'))
    e=d[1]; r=e['r']; R=[list(x) for x in e['R']]; T=e['T']
    print('T',T,'r',r)
    for delta in range(-12,13):
        twoc=T+delta
        if twoc%2: continue
        n=twoc//2+1
        s=('X',r,[list(x) for x in R],('X',0),[[2,n],[1,1]])
        log=[]
        for it in range(400):
            try: b=batch(s)
            except Exception as ex: log.append('EXC '+str(ex)[:40]); break
            if b: tag,s2,u=b
            else:
                p=rule(s)
                if p is None: log.append('NONE'); break
                tag,s2=p
            if tag in ('N','C9') or tag.startswith('Y0') or tag=='Q1':
                log.append((tag,s[0],s[1],str(s[4])[:30])); 
                if tag=='N' or tag=='Q1' or len(log)>4: break
            s=s2
        print('T-2c',-delta,log,flush=True)
th=threading.Thread(target=main); th.start(); th.join()
