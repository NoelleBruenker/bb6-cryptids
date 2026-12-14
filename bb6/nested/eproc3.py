from eproc2 import ep, s
import itertools
cases=[]
for n in range(0,4):
    for m in range(1,7):
        cases.append((1,)*n+(0,)*m)
for x in [2,4,6,8]:
    for b in range(0,3): cases.append((x,)+(1,)*b)
for n in range(1,4):
    for x in [2,4]: cases.append((1,)*n+(x,))
for n in range(0,3):
  for j in range(0,3):
    cases.append((1,)*n+(0,)+(1,)*j+(0,)*4)
    cases.append((1,)*n+(2,0)+(1,)*j+(0,)*4)
for P in cases:
    x=ep(P,40)
    if x is None: print(s(P),'timeout'); continue
    ops,steps,inc,Pf,d1,d2=x
    print(f'{s(P):>14} ops {ops:5} inc {inc} final {s(Pf):>12} dB1 {d1:2} dB2=ops*2^B1? {d2==ops*2**40}')
