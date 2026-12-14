import sys,threading
sys.setrecursionlimit(10**6); threading.stack_size(512*1024*1024)
from memo import proc
def main():
    for pre in [(),(0,),(2,),(0,0),(3,),(0,2),(1,0,1)]:
        row=[]
        for n in range(0,9):
            t,i,S=proc(pre+(1,)*n+(2,)); row.append(t)
        print(pre,row,flush=True)
th=threading.Thread(target=main); th.start(); th.join()
