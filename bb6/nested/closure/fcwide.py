# frontclose with a wide digit-tail set: every r in 3..36 (step 3), every list of length 1..4 over digits 0..4,
# plus random longer lists. Seeds = the 210 closed fronts. Checks closure is not an artifact of the 14 sample tails.
import itertools,random,sys,pickle,collections
import frontclose as fc
fc.K=4
fc.K=4
random.seed(1)
T=[]
for r in range(3,37,3):
    for L in range(1,4):
        for ds in itertools.product(range(5),repeat=L): T.append((r,list(ds)))
for _ in range(300):
    T.append((3*random.randint(1,12),[random.randint(0,6) for _ in range(random.randint(4,9))]))
T.append((6,[]))
random.shuffle(T)
fc.TAILS=T[:int(sys.argv[1])] if len(sys.argv)>1 else T
print('tails',len(fc.TAILS),flush=True)
from multiprocessing import Pool
seen=pickle.load(open('extra_seeds_fixed.pkl','rb'))
R=collections.Counter(); NEW=set(); E={}
with Pool(4) as p:
    for f,nf,r,e in p.imap_unordered(fc.job,sorted(seen),chunksize=2):
        R.update(r); NEW|=(nf-seen)
        for k,v in e.items(): E.setdefault(k,v)
print(dict(R)); print('NEW',len(NEW),sorted(NEW)[:20])
for k,v in E.items(): print(k,v)
