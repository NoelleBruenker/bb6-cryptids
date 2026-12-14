from gmap2 import first_nest
import sys
for j in range(0,4):
    for L in range(0,9):
        ks=[0]+[0]*L+[1]+[0]*20
        print(j,L,first_nest(j,ks,3000)); sys.stdout.flush()
