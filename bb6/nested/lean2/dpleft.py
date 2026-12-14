from piece import *
# Dp phase: '0 111 D> 0'; left pass should reach D on the separator left of '0 111'?
print(find('0 1 1 1','D','0', lambda t,p,q,k,h: k>0 and q=='D' and p<=h-4))
# Y phase
print(find('0 1 1 1 0','F','0 1 0', lambda t,p,q,k,h: k>0 and q=='D' and p<=h-5))
# Y'0' (prefix 0 then word start)
print(find('0 1 1 1 0','F','0 0 0 1 0', lambda t,p,q,k,h: k>0 and q=='D' and p<=h-5))
# X
print(find('0 1 1','E','1 0', lambda t,p,q,k,h: k>0 and q=='D' and p<=h-3))
