import pickle,sys,time
from sym import step,norm
def sh(R): return ' '.join(f'{d}^{c}' if c<10**6 else (f'{d}^({c.desc()})' if hasattr(c,'desc') else f'{d}^(~2^{c.bit_length()})') for d,c in R)
def c9(r,R):
    j=(r-9)//6; out=[[0,3],[0,2*j],[1,1]]
    for d,c in R:
        k=(d-1)//2
        if k==0: out.append([1,c])
        else:
            if c>10**6: raise OverflowError
            for _ in range(c): out+=[[0,2*k],[1,1]]
    return 3,norm(out)
if __name__=='__main__':
  r,R,T=pickle.load(open('nest3.pkl','rb'))
  logT=[T.bit_length()]; t0=time.time()
  for ev in range(int(sys.argv[1])):
      if r%6==3:
          r,R=c9(r,R); print('C9 ->',r,sh(R)[:300],flush=True)
      else:
          print('N at r',r,'D',sh(R)[:600]); break
      T=0; n=0
      while True:
          x=step(r,R)
          if x is None: break
          r,R,t=x; T+=t; n+=1
          if time.time()-t0>100: print('slow',n,r,len(R)); sys.exit()
      print('  bigend r',r,'runs',len(R),'log2 steps',T.bit_length(),'ops',n,flush=True)
      print('  D',sh(R)[:400])
  pickle.dump((r,R),open('toploop.pkl','wb'))
  