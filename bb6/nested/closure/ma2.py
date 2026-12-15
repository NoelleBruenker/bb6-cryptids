import sys,pickle; sys.set_int_max_str_digits(0)
sys.path.insert(0,'clos')
from phi import phi
d=pickle.load(open('marg4_1_2_2_2.pkl','rb'))
def ex(R): return [d for d,c in R for _ in range(c)]
for idx,cut in [(2,20),(4,18),(5,20)]:
    R=d[idx]['R']; P=ex(R[:cut]); tail=R[cut:]
    print(idx,'tail',[(a,b if not hasattr(b,'__class__') or isinstance(b,int) else 'H') for a,b in tail][:6])
    for suf in ([2],[2,0],[0],[2,1],[1,2],[1,2,0]):
        v=phi(P+suf); print('  phi(P+%s)='%suf,v,v+2,(v+2)/4, (v+2)/8)
print(148259359*4, 506206085*8, 148259359)
