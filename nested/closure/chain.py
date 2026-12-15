from macro import *
from fz import TR
import sys
def tmrun(c,maxs):
    L,s,R=c; tape=list(L+R+'0'*20); pos=len(L); st=s; ext=0
    for n in range(1,maxs):
        if pos>=len(tape)-3: tape+=['0']*50
        if pos<0: tape.insert(0,'0'); pos=0
        b=int(tape[pos]); tr=TR[st,b]
        if tr is None: return n
        w,d,ns=tr; tape[pos]=str(w); pos+=d; st=ns
    return None
if __name__=="__main__":
  for R in ['0100010','010'+'101010'+'0010','010'+'0010110'+'0010','0100010110101010'+'0010']:
    for ds in ([1],[3],[1,1],[5]):
      for r in (6,12):
        n=tmrun(cfg('Yg',r,ds,R),2000000)
        print(r,ds,R,'HALT at' if n else 'no halt',n)
  