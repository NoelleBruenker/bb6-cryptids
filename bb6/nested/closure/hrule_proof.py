"""Proof (by exact segment walks + induction) of two macro rules that explain the only non-local gap family:
 (H)  Aw(ds, H_{3m+1}·R) = Aw(ds+[1]+[0]*(2m-1), R)      for m >= 1
 (H1) Aw(ds, H_1·W_{3k+2}·R) = Aw(ds+[2]+[0]*(2k), R)     for k >= 0
where H_h = 0(10)^h, W_n = 00(10)^n, and Aw(S,T) is the TM config  L_enc(r,S)+'0111' | state A on T.
A segment walk runs the TM from the left end of a segment in a given state; it must never move left of the segment and it ends
when the head first steps past the segment's right end. Such a walk does not depend on anything outside the segment, so walks
compose, and an equal start/end state over a repeated segment gives the induction for every repetition count.
Also checks both rules against the raw TM on random instances."""
from fz import TR
import random
def walk(seg,st):
    tape=list(seg); pos=0
    for t in range(10000):
        if pos<0: raise AssertionError('left exit '+seg+st)
        if pos==len(seg): return st,''.join(tape)
        b=int(tape[pos]); w,d,ns=TR[st,b]; tape[pos]=str(w); pos+=d; st=ns
    raise AssertionError('long')
ok=True
# W_{3k+2} = '00' + ('101010')^k + '1010'
assert walk('00','A')==('C','11'); assert walk('101010','C')==('C','011011'); assert walk('1010','C')==('A','0111')
# H_{3m+1} = '0' + ('101010')^m + '10'
assert walk('0','A')==('B','1'); assert walk('101010','B')==('B','101101'); assert walk('10','B')==('A','11')
# H_1 = '010'
assert walk('010','A')==('A','111')
import re
enc=lambda ds:''.join('0'+'1'*(3*d+2) for d in ds)
for m in range(1,8):
    left='0111'+'1'+'101101'*m+'11'; assert left==enc([1]+[0]*(2*m-1))+'0111', m
for k in range(0,8):
    left='0111'+'111'+'11'+'011011'*k+'0111'; assert left==enc([2]+[0]*(2*k))+'0111', k
print('segment walks + encodings: PROVED (H) for all m>=1 and (H1) for all k>=0')
# raw-TM cross-check
import full
from macro import cfg
from full import fstep
W=lambda n:'00'+'10'*n
def toC(st):
    for i in range(10000):
        st=fstep(st)
        if st[0]=='C': return st
def norm(c): return (c[0],c[1],c[2],c[3].rstrip('0'))
random.seed(7); bad=0; n=0
for trial in range(3000):
    m=random.randint(0,6); h=3*m+1; r=3*random.randint(1,6)
    ws=[random.randint(1,12) for _ in range(random.randint(1,5))]
    rest=''.join(W(x) for x in ws)+W(1); ds=[random.randint(0,6) for _ in range(random.randint(1,6))]
    if m==0 and ws[0]%3!=2: continue
    g=full.tm_to_C(cfg('Aw',r,list(ds),'0'+'10'*h+rest),maxs=10**6)
    alt=toC(('Aw',r,ds+[1]+[0]*(2*m-1),rest)) if m>=1 else toC(('Aw',r,ds+[2]+[0]*(2*(ws[0]//3)),''.join(W(x) for x in ws[1:])+W(1)))
    n+=1; bad+=norm(g)!=norm(alt)
print('raw-TM cross-check',n,'instances, mismatches',bad)
