from fz import *
import collections
def words(rr):
    # rr: right string from head (rstripped). X: starts with '1'
    m=re.fullmatch(r'((?:10)+)((?:00(?:10)+)*)0*',rr+'0')
    if not m: return None
    return (len(m.group(1))//2, [len(w)//2-1 for w in re.findall(r'00(?:10)+',m.group(2))])
bad=collections.Counter(); good=0; seqs=collections.Counter()
if __name__=="__main__":
  for r,ds in [(6,[1,1]),(6,[1,3]),(6,[1,1,1]),(12,[1,5,1]),(6,[1,3,5]),(12,[1,1,3,1])]:
     t='1'*r+enc(ds)+'01'; out,why=run(t+'0'*10,len(t),'B',400000)
     prev=None
     for n,(ph,l,rr) in out:
         if ph=='X':
             w=words(rr)
             if w is None: bad[rr[:40]]+=1
             else: good+=1
     print(r,ds,why,len(out))
 print('good',good); print(bad.most_common(20))
 