import sys,random
from collections import Counter
from msim import rule, alt
def nested(s,C,maxk=10**6):
    """run from an outer Dp state (which nests) until back to outer phase; count events"""
    k=0; depth_max=0
    while True:
        p=rule(s)
        if p is None: return 'NONE',s,k
        kind=p[0]; ph,r,D,pre,F=s
        if kind in('N','C9'): C[kind,ph,'jj=%s'%(alt(pre,'10') if ph=='X' else '-')]+=1
        elif kind=='X': C['Xeat','m%%3=%d'%(F[0]%3),'m=1' if F[0]==1 else 'm>1']+=1
        elif kind in('DW','DH','Y0','YE','Q1'): C[kind]+=1
        s=p[1]; k+=1
        depth_max=max(depth_max,len(s[4]))
        if s[0] in('Dp','Q') and not s[4] and s[3]=='' and k>1: return 'OUT',s,k
        if k>maxk: return 'LONG',s,k
if __name__=='__main__':
    random.seed(int(sys.argv[1])); C=Counter(); R=Counter()
    for it in range(int(sys.argv[2])):
        r=random.choice([6,12,18,24,30,36,9,15,21]); n=random.randint(1,int(sys.argv[3]))
        ds=tuple([random.choice([1,1,1,3,5,7,9,11]) for _ in range(n)])
        res,s,k=nested(('Dp',r,ds,'',()),C)
        R[res]+=1
        if res!='OUT': print(res,(r,ds),k,s[0],s[1],s[2][:12],s[3][:12],s[4][:12],flush=True)
    print(dict(R))
    for k,v in sorted(C.items(),key=lambda x:-x[1]): print(v,k)
