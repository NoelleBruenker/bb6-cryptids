import sys
sys.path.insert(0, "/home/claude/ext/bbe/tools/py")
from bbtools import symtm
M = "1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD---"
for a,b in [("L 111 A> 0 0 (101010)^k 1 0 0 0 R","L 11111 (011011)^k 0 111 0 F> 0 R"),
            ("L 111 A> 0 0 (101010)^k 1 0 0 0 1 R","L 11111 (011011)^k 0 111 0 F> 0 1 R"),
            ("L 111 A> 0 0 (101010)^k 1 0 0 0 1 0 R","L 11111 (011011)^k 0 111 0 F> 0 1 0 R")]:
    try: symtm.prove(M,'walk1',a,b,max_seg=30); print('OK',a)
    except Exception as e: print('FAIL',a,repr(e)[:200])
