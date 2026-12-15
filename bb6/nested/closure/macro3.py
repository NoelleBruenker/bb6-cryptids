# macro2.step plus the Lean-proved rules of HwRules2.lean (the last raw-TM fallbacks met by the closure).
# Every rule holds for ANY tape R after the literal prefix shown (Lean: any R).
import re
import macro2
from macro import Gap
def step(st):
    kind,r,ds,T=st
    if kind=='Aw':
        t=T+'0'*16
        m=re.match(r'0((?:101010)+)(?=0)',t)          # H_{3q+3} exactly (next cell 0)
        if m:
            q1=len(m.group(1))//6; rest=T[m.end():]; rt=rest+'0'*16
            if rt.startswith('001010'): return ('C',r,ds+[1]+[0]*(2*q1-1),'0010110'+rest[6:])
            if rt.startswith('0010000') or rt.startswith('001000'):
                if rt.startswith('001000'): return ('C',r,ds+[1]+[0]*(2*q1-1),'0010100'+rest[6:])
        if t.startswith('010') and t[3]=='0':        # H_1 exactly
            rest=T[3:]; rt=rest+'0'*16
            if rt.startswith('001000101'[:9]) and rt.startswith('0010001010'):
                return ('C',r,ds+[2],'0010110'+rest[10:])
            w1=re.match(r'00((?:101010)*)10',rt)
            if w1 and not rt[w1.end():].startswith('10'):
                j=len(w1.group(1))//6; aft=rest[w1.end():]
                if (aft+'0'*8).startswith('001000'):   # W_{3j+1}, W1, then '00' R  ->  '0010100' R   (aw_h1_wq1_w1)
                    return ('C',r,ds+[2]+[0]*(2*j),'0010100'+aft[6:])
                if aft.strip('0')=='':                  # W_{3j+1} last before blank
                    return ('C',r,ds+[2]+[0]*(2*j),'001')
            w=re.match(r'00((?:101010)+)(1?)(0?)',rt)
            if w:
                j1=len(w.group(1))//6
                after=rt[2+6*j1:]
                if after.startswith('00'):                       # W_{3j+3} then a word
                    return ('C',r,ds+[2]+[0]*(2*j1-1),'0010'+rest[2+6*j1+2:])
                if after.startswith('10001010'):                 # W_{3j+4} then W_{m+2}
                    return ('C',r,ds+[2]+[0]*(2*j1),'0010110'+rest[2+6*j1+8:])
    return macro2.step(st)
