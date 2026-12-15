import sys,pickle; sys.set_int_max_str_digits(0); sys.setrecursionlimit(10**6)
sys.path.insert(0,'clos')
from phi import phi
from rlproc import proc,norm
import random
def ex(R): return [d for d,c in R for _ in range(c)]
bad=0
for _ in range(300):
    D=[random.choice([0,1,1,2,3,4,5]) for _ in range(random.randint(1,8))]
    R=norm(tuple((d,1) for d in D))
    t=proc(R)[0]
    if t!=phi(D): bad+=1; 
    if bad and bad<3 and t!=phi(D): print(D,t,phi(D),phi(D[::-1]))
print('bad',bad)
d=pickle.load(open('marg4_1_2_2_2.pkl','rb'))
for i,e in enumerate(d):
    print(i,e['kind'],'r',e['r'],'R',e['R']); print('   out/F',e.get('out',e.get('F')),'r2',e.get('r2'),'u',e.get('u'),'T',e.get('T'))
