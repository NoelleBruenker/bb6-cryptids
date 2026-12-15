import gaploc, full, pickle, collections
import frontclose as fc; fc.K=4
import fcexact
from multiprocessing import Pool
# single process so STAT is collected
seen=sorted(fcexact.seen)
for f in seen: fcexact.job(f)
print('closure (fcexact):')
for k,v in sorted(gaploc.STAT.items()): print(' TM state',k,'maxsteps',v[0],'maxleft',v[1],'maxright',v[2],'count',v[3])
