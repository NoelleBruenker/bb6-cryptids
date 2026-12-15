from gmap2 import first_nest
import sys
for j in (2,3):
    for L in list(range(0,14))+[16,20,24]:
        for k0 in (0,):
            ks=[k0]+[0]*L+[1]+[0]*30
            print(j,L,first_nest(j,ks,4000)); sys.stdout.flush()
