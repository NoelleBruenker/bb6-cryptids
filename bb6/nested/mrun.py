import sys,random
from collections import Counter
from msim import rule
def run(s,K):
    c=Counter()
    for i in range(K):
        p=rule(s)
        if p is None: return i,s,c
        c[p[0]]+=1; s=p[1]
    return K,s,c
if __name__=='__main__':
    random.seed(int(sys.argv[1]))
    for it in range(int(sys.argv[2])):
        r=random.choice([3,6,9,12,15,18,24,30]); n=random.randint(0,12)
        D=tuple(random.choice([0,1,1,1,2,3,5]) for _ in range(n))
        i,s,c=run(('Dp',r,D,'',()),int(sys.argv[3]))
        if i<int(sys.argv[3]): print('STUCK',(r,D),i,s[0],s[1],s[2][:20],s[3][:20],s[4][:20],dict(c))
    print('done')
