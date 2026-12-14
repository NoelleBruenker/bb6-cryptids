from macro import *
import collections
def key(c):
    L,s,R=c; L=L.lstrip('0'); 
    return (s, L, R.rstrip('0') if len(R.rstrip('0'))>0 else '')
def tm_from(c, target, maxs):
    L,s,R=c; tape=list(L+R+'0'); pos=len(L); st=s; off=0
    tk=key(target)
    for n in range(1,maxs+1):
        if pos<0: tape.insert(0,'0'); pos=0
        if pos>=len(tape): tape.append('0')
        b=int(tape[pos]); tr=TR[st,b]
        if tr is None: return 'HALT'
        w,d,ns=tr; tape[pos]=str(w); pos+=d; st=ns
        if st==tk[0]:
            s=''.join(tape); Ls=s[:pos].lstrip('0'); Rs=s[pos:].rstrip('0')
            if Ls==tk[1] and Rs==tk[2] and (pos<len(s)): return n
            if Ls==tk[1] and Rs==tk[2]: return n
    return None
if __name__=="__main__":
  pass
st=None
if __name__=="__main__": st=("P",int(sys.argv[1]),[int(x) for x in sys.argv[2].split(',')],'')
if __name__=="__main__":
  N=int(sys.argv[3]); cnt=collections.Counter(); bad=0
  for it in range(N):
      try: nx=step(st)
      except Gap as g: print('GAP at',it,st[0],st[1],st[2][-6:],st[3][:30],'::',g); break
      cnt[st[0]+'>'+nx[0]]+=1
      c1=cfg(*st); c2=cfg(*nx)
      n=tm_from(c1,c2,200000) if it<int(sys.argv[4]) else -1
      if n is None or n=='HALT':
          print('MISMATCH',it,st[0],'->',nx[0],st[2][-5:],st[3][:30],'=>',nx[2][-5:],nx[3][:30]); bad+=1
          if bad>3: break
      st=nx
  print('done',it,dict(cnt)); print('final',st[0],st[1],len(st[2]),len(st[3]))
  