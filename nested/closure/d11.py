from fz import *
t='1'*6+enc([1,3])+'01'; out,why=run(t+'0'*10,len(t),'B',200000)
k=0
for i,(n,(ph,l,rr)) in enumerate(out):
    if '11' in rr[:200] and ph=='Y':
        for m,(p2,l2,r2) in out[i-6:i+4]: print('   ',m,p2,l2[-24:],'|',r2[:60])
        k+=1
        if k>1: break
        print('==')
