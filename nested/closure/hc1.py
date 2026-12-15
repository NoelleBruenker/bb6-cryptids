import sys,pickle,threading; sys.setrecursionlimit(10**6); threading.stack_size(1<<29); sys.set_int_max_str_digits(0)
import rltop
from rlproc import norm
from tower import isH
d=pickle.load(open('marg4_1_2_2_2.pkl','rb'))
R=d[2]['R']   # P 1^m 2 0
def sh(R): return ' '.join((f'{a}^{"H" if isH(b) else b}' if (isH(b) or b!=1) else f'{a}') for a,b in R)
def main():
    base=R[-3][1]
    for dm in list(range(0,12))+[16,32,64,128]:
        RR=list(R); RR[-3]=(1,base+dm)
        r2,D2,T=rltop.top_pure(3,tuple(RR),maxit=10**5)
        D2=list(D2); head=D2[:-3]
        print(dm,(base+dm)%12,'r2',r2,'head:',sh(head),'| tail:',sh(D2[-3:]) ,flush=True)
th=threading.Thread(target=main); th.start(); th.join()
