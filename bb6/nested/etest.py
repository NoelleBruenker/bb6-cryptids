import random
from sym import step,norm,flat
random.seed(11); bad=0; tot=0; used=0
for it in range(400):
    P=[random.choice([0,0,1,1,1,2,3,5]) for _ in range(random.randint(1,7))]
    y=random.choice([3,5,7,9]); B1=random.randint(64,70); B2=random.randint(0,5)
    R0=norm([[y,1]]+[[d,1] for d in P]+[[1,B1],[3,1],[1,B2]])
    # accelerated
    rA,RA=99,R0; SA=0; n=0
    while n<4000:
        if not any(d%2==0 for d,c in RA[1:]): break
        x=step(rA,RA)
        if x is None: break
        rA,RA,t=x; SA+=t; n+=1
    # reference: disable E-laws by making B1 check fail? use accel=True but with B1<64 is different dynamics; instead run plain without E by monkeypatch
    import sym
    rB,RB=99,R0; SB=0; m=0
    while m<200000:
        if not any(d%2==0 for d,c in RB[1:]): break
        # step without E-laws: temporarily mark tail as small by wrapping
        x=sym.step(rB,RB,accel=True,noE=True) if 'noE' in sym.step.__code__.co_varnames else None
        if x is None: break
        rB,RB,t=x; SB+=t; m+=1
    tot+=1
    if (rA,RA,SA)!=(rB,RB,SB):
        bad+=1
        if bad<5: print('BAD',y,P,B1,'\n A',RA[-5:],SA.bit_length() if not hasattr(SA,'desc') else SA,'\n B',RB[-5:],SB.bit_length())
    if n<m: used+=1
print('tot',tot,'bad',bad,'accelerated',used)
