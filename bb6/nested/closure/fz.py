import re, sys, random
M="1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD---"
TR={}
for i,s in enumerate(M.split('_')):
    for b in (0,1):
        t=s[3*b:3*b+3]; TR["ABCDEF"[i],b]=None if t[2]=='-' else (int(t[0]),1 if t[1]=='R' else -1,t[2])
def enc(ds): return ''.join('0'+'1'*(3*d+2) for d in ds)
DIG=r'(?:0(?:111)*11)'
PH={ # (state, left regex, head+right regex)
 'P':('B', r'1+'+DIG+r'*01$', r'^0*$'),
 'Q':('B', r'1+'+DIG+r'*01111$', r'^0*$'),
 'Dp':('D', r'1+'+DIG+r'*0111$', r'^0'),
 'Y':('F', r'1+'+DIG+r'*01110$', r'^0'),
 'X':('E', r'1+'+DIG+r'*011$', r'^1'),
}
def classify(tape,pos,st):
    for name,(s,lre,rre) in PH.items():
        if st!=s: continue
        left=''.join(tape[:pos]).lstrip('0'); right=''.join(tape[pos:]).rstrip('0')
        if re.fullmatch(lre[:-1] if lre.endswith('$') else lre,left) and re.match(rre,right+'0'):
            return name,left,right
    return None
def run(tape,pos,st,maxs):
    tape=list(tape); n=0; out=[]
    while n<maxs:
        if pos<0: tape.insert(0,'0'); pos=0
        if pos>=len(tape): tape.append('0')
        b=int(tape[pos]); tr=TR[st,b]
        if tr is None: return out,'HALT'
        w,d,ns=tr; tape[pos]=str(w); pos+=d; st=ns; n+=1
        if st in 'BDFE':
            c=classify(tape,pos,st)
            if c: out.append((n,c))
    return out,'MAX'
