from far import *
import itertools,sys
TM,S=parse('1RB0LC_1RC1RE_1RD0RA_0LE0RF_1RA0LD_1LD---')
def build(mr,md,zc,sep_r=True):
    # states: Z (leading zeros), R_i (in first 1-run, len mod mr), A_z (zeros after ones, z=1..zc), B_i (in later 1-run mod md)
    st=['Z']+[('R',i) for i in range(mr)]+[('A',z) for z in range(1,zc+1)]+[('B',i) for i in range(md)]
    if not sep_r: pass
    ix={s:i for i,s in enumerate(st)}
    D=[]
    for s in st:
        if s=='Z': d0,d1='Z',('R',1%mr)
        elif s[0]=='R': d0,d1=('A',1),('R',(s[1]+1)%mr)
        elif s[0]=='A': d0,d1=('A',min(s[1]+1,zc)),('B',1%md)
        else: d0,d1=('A',1),('B',(s[1]+1)%md)
        D.append((ix[d0],ix[d1]))
    return D
for mr in (1,2,3,6):
    for md in (1,2,3,6):
        for zc in (1,2,3):
            D=build(mr,md,zc)
            r=check(TM,S,D)
            print(mr,md,zc,len(D),r,flush=True)
            if r: sys.exit()
