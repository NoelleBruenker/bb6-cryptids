import sys
sys.path.insert(0, "/home/claude/ext/bbe/tools/py")
from bbtools import symtm
M = "1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD---"
tests=[
 ("walk1","L 111 A> 0 0 (101010)^k 1 0 0 R","L 11111 (011011)^k 0 111 0 F> R"),
 ("walk2","L 111 A> 0 0 (101010)^k 1 0 1 0 R","L 11111 (011011)^k 0 111 A> R"),
 ("walk3","L 111 A> 0 0 (101010)^k 1 0 1 0 1 0 0 R","L 11111 (011011)^k 0 11 0 111 D> R"),
]
for name,a,b in tests:
    try: symtm.prove(M,name,a,b,max_seg=30); print('OK',name)
    except Exception as e: print('FAIL',name,repr(e)[:200])
