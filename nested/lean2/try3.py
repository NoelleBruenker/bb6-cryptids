import sys
sys.path.insert(0, "/home/claude/ext/bbe/tools/py")
from bbtools import symtm
M = "1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD---"
cands=["L 11111 (011011)^k 0 11 0 111 A> R","L 11111 (011011)^k 0 11 0 11 111 A> R","L 11111 (011011)^k 0 11 0 1 111 A> R","L 11111 (011011)^k 0 11 0 11 A> R"]
for c in cands:
    try:
        symtm.prove(M,"half2","L 111 A> 0 0 1 0 0 (101010)^k 1 0 1 0 R",c,max_seg=30); print('OK',c)
    except Exception as e: print('FAIL',c,repr(e)[:150])
