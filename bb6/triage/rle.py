# rle.py : read rec output on stdin, print compressed tape (runs of 0/1, then repeated-unit compression)
import sys,itertools,re
def rle(s): return [(k,len(list(g))) for k,g in itertools.groupby(s)]
def comp(tokens):
    # greedy: compress repeats of units of length 1..4 tokens
    out=[];i=0
    while i<len(tokens):
        best=None
        for L in (2,4,1,6,8):
            u=tokens[i:i+L]; n=1
            while tokens[i+n*L:i+(n+1)*L]==u: n+=1
            if n>=3 and (best is None or n*L>best[0]*best[1]): best=(n,L)
        if best: n,L=best; out.append('('+''.join(tokens[i:i+L])+f')^{n}'); i+=n*L
        else: out.append(tokens[i]); i+=1
    return ' '.join(out)
for line in sys.stdin:
    p=line.split()
    if p[0]=='HALT': print(line); continue
    t,st,h,tp=p
    toks=[f'{k}^{n}' if n>1 else k for k,n in rle(tp)]
    print(t,st,comp(toks)[:500])
