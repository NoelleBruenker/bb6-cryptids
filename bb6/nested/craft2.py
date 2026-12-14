from craft import go
for r in [6,12]:
  for D in [(1,),(1,1),(3,)]:
    for L in [5,20,100,400]:
      for mid in [(2,),(5,),(2,2,5)]:
        F=(1,1)+mid*L+(1,)
        print(r,D,L,mid,go(('X',r,D,'10',F)),flush=True)
