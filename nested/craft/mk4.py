import random,sys
random.seed(int(sys.argv[1])); mode=sys.argv[3]
# raw config: left = 1^r (0 1^m)*  ; state any; right = tokens
def left():
    s='1'*random.randint(1,30)
    for _ in range(random.randint(0,8)):
        m=random.randint(1,25)
        if 'L3' in mode: m=3*random.randint(0,8)+2
        s+='0'+'1'*m
    return s
def tok():
    k=random.random()
    if 'R' in mode:
        # arbitrary blocks without 111 and 11 only in 0110
        return random.choice(['0','00','10','010','0110','000'])
    if k<0.55: return '00'+'10'*random.randint(1,9)
    if k<0.8: return '0010110'+'10'*random.randint(0,6)
    return '0'+'10'*random.randint(0,7)
for _ in range(int(sys.argv[2])):
    L=left(); s=random.choice('ABCDEF')
    R=''.join(tok() for _ in range(random.randint(0,12)))
    # head: in state s reading R[0]
    print(L,s,R or '-')
