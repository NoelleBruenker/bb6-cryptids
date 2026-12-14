import os, sys
sys.path.insert(0, "/home/claude/ext/bbe/tools/py")
from bbtools import symtm
M = "1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD---"
tests=[
 ("x_word", "L 111 A> 0 0 (10)^n 10 10 R", "L 11111 0 111 0 F> 0 (10)^n 10 R"),
]
for name,a,b in tests:
    try:
        t,fin=symtm.prove(M,name,a,b,max_seg=30)
        print('OK',name); print(t[:300])
    except Exception as e:
        print('FAIL',name,repr(e)[:500])
