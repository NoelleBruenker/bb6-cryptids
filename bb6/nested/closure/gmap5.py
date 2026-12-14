from gmap2 import first_nest
import sys
for j,L in [(0,0),(0,2),(0,4),(1,0),(1,3),(2,0),(2,5),(2,9)]:
    ks=[0]+[0]*L+[1]+[0]*8
    print(j,L,first_nest(j,ks,150000)); sys.stdout.flush()
