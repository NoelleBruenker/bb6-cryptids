exec(open('drift.py').read().split('a,b=0,3')[0])
a,b=0,3;fr=[];small=[];pd=False;n=0
while n<3000000:
    d=b>2*a+2
    if pd and not d:
        fr.append(b/(2*a+2) if a.bit_length()<1000 else (b>>(a.bit_length()-50))/((2*a+2)>>(a.bit_length()-50)))
        small.append((a,b))
    pd=d;a,b=rule(a,b);n+=1
fr.sort();m=len(fr)
print('chain ends',m,'deciles of b_end/(2a+2):',[round(fr[int(m*q)],3) for q in [.1,.2,.3,.4,.5,.6,.7,.8,.9]])
print('b_end parity even frac',sum(1 for a,b in small if b%2==0)/m)
print('sum 1/(a+1) over chain ends (heuristic expected #halts so far):',sum(1/(a+1) for a,b in small))
print('first chain ends',small[:10])
