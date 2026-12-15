import sys,threading
sys.setrecursionlimit(10**6); threading.stack_size(512*1024*1024); sys.set_int_max_str_digits(0)
from rltop import top_pure,show
from itertools import groupby
import rlproc
def main():
    D=[1,0,1]+[0]*5+[1,0,3,0,0,1,4,0,1,1,4,0,1,2,0,2,1,2,0]
    R=tuple((d,len(list(g))) for d,g in groupby(D))
    try:
        r,D2,T=top_pure(3,R,maxit=3000,verbose=200)
        print('END r',r,show(D2)[:500],'T bits',T.bit_length())
    except TimeoutError: print('timeout')
    print(rlproc.STATS, rlproc.proc.cache_info().currsize)
th=threading.Thread(target=main); th.start(); th.join()
