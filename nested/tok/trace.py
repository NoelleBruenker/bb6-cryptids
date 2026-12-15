import absT2 as A
from collections import deque
par={A.start:None}; q=deque([A.start]); hit=None
while q and not hit:
    st=q.popleft()
    for n in A.succ(st):
        if n not in par:
            par[n]=st; q.append(n)
            if n[0]=='C' and n[1]=='z' and n[2][0][0][0]=='X': hit=n; break
p=hit; path=[]
while p: path.append(p); p=par[p]
for s in reversed(path): print(s[0],s[1],s[2])
