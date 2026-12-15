import sys,random
sys.path.insert(0,'/mnt/project-files/bb6/nested/closure')
exec(open('/tmp/hx2.py').read().split("if __name__")[0])
random.seed(5); jobs=[]
toks=[lambda:('W',random.randint(1,14)), lambda:('W',random.choice([1,2,2,2,4,5])), lambda:('X',random.randint(0,6)), lambda:('H',random.randint(1,8))]
enc={'W':W,'X':X,'H':H}
for _ in range(500):
    tk=[random.choice(toks)() for _ in range(random.randint(1,14))]
    T=''.join(enc[a](b) for a,b in tk)+W(1)
    j=random.randint(0,4); ks=[random.choice([0,0,0,1,2,3]) for _ in range(random.randint(1,12))]
    words=''.join('00'+'10'*(3*k+2) for k in ks)
    jobs.append(((('Yg',3,[0]*(2*j+1),('0'+words+T)[4:]),5000),tk,j,ks))
for (job,tk,j,ks) in jobs:
    o=run(job)
    if o.get('HALT'): print('HALT',j,ks,tk)
    if o.get('W1o') or o.get('W2o'): print('W?o',dict(o),j,ks,tk)
