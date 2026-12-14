import pickle
from msim2 import rule
s=('Dp',3,(0,),('D',),())
for k in range(5402): s=rule(s)[1]
print(s[0],s[1],len(s[2]),s[3],len(s[4]))
pickle.dump(s,open('s5402.pkl','wb'))
from collections import Counter
print(Counter(s[2]))
print([i for i,d in enumerate(s[2]) if d!=1][:50])
