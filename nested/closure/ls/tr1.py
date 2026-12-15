import sys
sys.path.insert(0,'/mnt/project-files/bb6/nested/closure')
import full
W=lambda n:'00'+'10'*n; X=lambda j:'0010110'+'10'*j; H=lambda p:'0'+'10'*p
enc={'W':W,'X':X,'H':H}
def run(j,toks,N,show=60):
    T=('0'+''.join(enc[t[0]](t[1]) if t[0]!='END' else W(1) for t in toks))[4:]
    st=('Yg',3,[0]*(2*j+1),T)
    for i in range(N):
        nx=full.fstep(st)
        mark=''
        if st[0]=='C' and nx[0]=='PC' and nx[2] and all(d%2 for d in nx[2]): mark='ALLODD'
        if st[0]=='C' and nx[0]=='Yg': mark='NEST front=%s'%st[3][:12]
        if i<show or mark: print(i,st[0],st[1],st[2][-12:],st[3][:40],mark)
        st=nx
run(int(sys.argv[1]),eval(sys.argv[2]),int(sys.argv[3]))
