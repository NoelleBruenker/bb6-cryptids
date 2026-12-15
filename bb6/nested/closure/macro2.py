# macro.step plus the two proved half-word rules (hrule_proof.py)
import re
import macro
from macro import Gap
_step=macro.step
def step(st):
    kind,r,ds,T=st
    if kind=='Aw':
        m=re.match(r'0((?:10)+)',T)
        if m and not T.startswith('00') and (T[m.end():]+'0').startswith('0'):
            h=len(m.group(1))//2
            if h%3==1 and h>=4: return ('Aw',r,ds+[1]+[0]*(2*(h//3)-1),T[m.end():])
            if h==1:
                w=re.match(r'00((?:10)+)',T[m.end():])
                if w and (T[m.end()+w.end():]+'0').startswith('0'):
                    n=len(w.group(1))//2
                    if n%3==2: return ('Aw',r,ds+[2]+[0]*(2*(n//3)),T[m.end()+w.end():])
    return _step(st)
