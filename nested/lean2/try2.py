import sys
sys.path.insert(0, "/home/claude/ext/bbe/tools/py")
from bbtools import symtm
M = "1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD---"
tests=[
 ("half0","L 111 A> 0 0 1 0 0 (101010)^k 0 R","L 11111 (011011)^k 0 111 D> R"),
 ("half1","L 111 A> 0 0 1 0 0 (101010)^k 1 0 0 0 1 0 R","L 11111 (011011)^k 0 11 0 111 0 F> 0 R"),
 ("half1b","L 111 A> 0 0 1 0 0 (101010)^k 1 0 0 0 1 R","L 11111 (011011)^k 0 11 0 111 0 F> 0 1 R"),
]
for name,a,b in tests:
    try:
        t,fin=symtm.prove(M,name,a,b,max_seg=30); print('OK',name)
    except Exception as e: print('FAIL',name,repr(e)[:300])
