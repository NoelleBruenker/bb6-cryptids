# Generate HwEnd2.lean: tapes written as bit strings with {..} templates, parens computed here.
import re
def tp(bits, tail):
    s=tail
    for b in reversed(bits): s='cons %s (%s)'%('true' if b=='1' else 'false', s)
    return s
def T(m):
    # {bits|tail} -> cons chain
    bits,tail=m.group(1).split('|',1)
    return '('+tp(bits.replace(' ',''), expand(tail))+')'
def expand(s):
    while True:
        s2=re.sub(r'\{([01 ]*\|[^{}]*)\}',T,s)
        if s2==s: return s
        s=s2
    return s
import sys
src=open(sys.argv[1] if len(sys.argv)>1 else "HwEnd2.tmpl").read()
open(sys.argv[2] if len(sys.argv)>2 else "HwEnd2.lean","w").write(expand(src))
