# Absorption lemma for the Aw-at-H_h (h = 1 mod 3) gap: inserting a word W_a with a = 2 mod 3 right after H_h leaves the output
# tape identical and changes the digit list by inserting a fixed block. Test over h, a, and random rests.
import itertools,random,collections
import full
from macro import cfg
W=lambda n:'00'+'10'*n
random.seed(5); R=collections.Counter(); ex=[]
for h in (1,4,7):
  for a in (2,5,8,11):
    for trial in range(150):
        ws=[random.randint(1,10) for _ in range(random.randint(0,4))]
        rest=''.join(W(n) for n in ws)+W(1)
        ds=[random.randint(0,5) for _ in range(random.randint(1,5))]
        o1=full.tm_to_C(cfg('Aw',3,list(ds),'0'+'10'*h+W(a)+rest),maxs=10**6)
        o2=full.tm_to_C(cfg('Aw',3,list(ds),'0'+'10'*h+rest),maxs=10**6)
        if o1[3]!=o2[3] or o1[1]!=o2[1]: R['tape_diff']+=1; ex.append((h,a,ws,o1[3][:20],o2[3][:20])); continue
        d1,d2=o1[2],o2[2]
        # find insertion: d1 = d2[:i]+blk+d2[i:]
        n=len(d1)-len(d2); found=None
        for i in range(len(d2)+1):
            if d1[:i]==d2[:i] and d1[i+n:]==d2[i:]: found=(i-len(ds),tuple(d1[i:i+n])); break
        if found is None: R['no_insert']+=1; ex.append((h,a,ws,d1[-8:],d2[-8:])); continue
        R[('ins',h%3,a,found)]+=1
for k,v in sorted(R.items(),key=str): print(k,v)
for e in ex[:5]: print(e)
