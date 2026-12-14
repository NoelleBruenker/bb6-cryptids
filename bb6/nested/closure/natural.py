import sys, collections
from full import *
res=collections.Counter()
for r in [3,6,9,12,15,18,24]:
  for m in range(1,int(sys.argv[1])):
    for pat in ([1]*m, [1]*m+[3], [3]+[1]*m, [1,3]+[1]*m):
      st=('P',r,list(pat),'')
      try:
        for it in range(int(sys.argv[2])):
            st=fstep(st)
      except Halt as h:
        res['HALT']+=1; print('HALT',r,pat,'macro',it,'tm',h,flush=True)
      except Gap as g: res['gap']+=1
      else: res['ok']+=1
print(res, FB.most_common(10))
