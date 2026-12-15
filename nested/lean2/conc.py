M="1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD---"
T={}
for i,st in enumerate(M.split('_')):
    for b in (0,1):
        s=st[3*b:3*b+3]
        T[('ABCDEF'[i],b)]=None if s=='---' else (int(s[0]),s[1],s[2])
def parse(s):
    """'L 111 A> 0 0 1 0' -> left cells, state, right cells (L/R markers ignored)"""
    left=[];right=[];st=None
    for tok in s.split():
        if tok in ('L','R'): continue
        if tok.endswith('>'): st=tok[0]; continue
        cells=[int(c) for c in tok]
        (right if st else left).extend(cells)
    return left,st,right
def run(s,stop,maxsteps=10000,pad=40):
    left,st,right=parse(s)
    tape=[0]*pad+left+right+[0]*pad; pos=pad+len(left); n=0
    while n<maxsteps:
        if stop(tape,pos,st,n): return tape,pos,st,n
        a=T[(st,tape[pos])]
        if a is None: return tape,pos,'HALT',n
        w,d,ns=a; tape[pos]=w; pos+= 1 if d=='R' else -1; st=ns; n+=1
    return None
def show(tape,pos,st,lo,hi):
    return ''.join(str(c) for c in tape[lo:pos])+' '+st+'> '+''.join(str(c) for c in tape[pos:hi])
