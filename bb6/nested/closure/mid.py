from fz import *
from xg import words
t='1'*6+enc([1,1])+'01'; out,why=run(t+'0'*10,len(t),'B',200000)
for i,(n,(ph,l,rr)) in enumerate(out):
    if ph=='X' and words(rr) is None and len(rr)>100:
        # find longest matching prefix
        for j in range(len(rr),0,-1):
            if re.fullmatch(r'((?:10)+|10110)((?:00(?:10)+)*)',rr[:j]): break
        print(n,'L',l[-20:],'R ok upto',j,'of',len(rr),':',rr[max(0,j-14):j],'|',rr[j:j+40])
        for m,(p2,l2,r2) in out[i-4:i+2]: print('   ',m,p2,l2[-20:],'|',r2[:30],len(r2))
        break
