from oracle import oracle
import sys
def show(args):
    a,b,n=oracle(*args)
    print(args,'->',n,'  ',b if isinstance(b,str) else (b[0],b[1],b[2][:14],b[3],b[4][:20],b[5][:8]))
for a in eval(sys.argv[1]): show(a)
