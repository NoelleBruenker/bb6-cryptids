import sys,collections
from ph import *
def comp(seq):
    out=[]
    for s in seq:
        if out and out[-1][0]==s: out[-1][1]+=1
        else: out.append([s,1])
    return ' '.join(f'{a}x{b}' if b>1 else a for a,b in out)
if __name__=='__main__':
    NJ=int(sys.argv[1]); s0=int(sys.argv[3]); sys.argv=[sys.argv[0],'0','0',sys.argv[2]]
    P=[]
    with Pool(4) as p:
        for o in p.imap_unordered(job,range(s0,s0+NJ),chunksize=16): P+=o
    C=collections.Counter(); bad=[]
    for p in P:
        n=p['end'][1]; xs=[t[0] for t in p['tr'] if t[1]=='X']
        same=any((x-n)%2==0 for x in xs)
        fronts=[t[1] if t[1]=='X' else t[1][:2] for t in p['tr']]
        key=(p['T'][:2], comp(fronts)[:60], p['end'][2][:2], 'PARITY-BREAK' if same else '')
        C[key]+=1
        if same: bad.append(p)
    print(len(P))
    for k,v in sorted(C.items(),key=lambda x:-x[1]): print(v,k)
    import pickle; pickle.dump(P,open('ph3_%d.pkl'%s0,'wb'))
