import re, sys, collections
sys.path.insert(0,'/home/claude/w/clos')
from macro import cfg
from fz import TR
K=int(sys.argv[1])
LG=re.compile(r'(?:1*0)?(?:11(?:111)*0)*(?:111)+|1+')  # outward: optional partial, digits, raw
RG=re.compile(r'(?:010110|10110|0110|110|0)?(?:0|10|0010110)*')
badL=collections.Counter(); badR=collections.Counter(); n=0
starts=[('P',r,[1]*m+x,'') for r in (3,6,12,18) for m in (2,4,7) for x in ([],[3],[1,3])]
for st0 in starts:
    L,s,R=cfg(*st0); tape=list(L+R+'0'*50); pos=len(L); st=s
    for step in range(int(sys.argv[2])):
        if pos>=len(tape)-3: tape+=['0']*64
        if pos<0: tape.insert(0,'0'); pos=0
        b=int(tape[pos]); tr=TR[st,b]
        if tr is None: print('HALT'); break
        w,d,ns=tr; tape[pos]=str(w); pos+=d; st=ns
        if step%7: continue
        s=''.join(tape)
        left=s[:pos][::-1].rstrip('0'); right=s[pos:].rstrip('0')
        lt=left[K:]; rt=right[K:]
        n+=1
        if lt and not LG.fullmatch(lt):
            badL[lt[:16]]+=1
            if sum(badL.values())<4: print('EX',st0,step,st,repr(s[max(0,pos-40):pos]),'|',repr(s[pos:pos+20]))
        if not RG.fullmatch(rt+'0'*(len(rt)%2)) and not RG.fullmatch(rt+'0'): badR[rt[:16]]+=1
print(n,'badL',sum(badL.values()),badL.most_common(6)); print('badR',sum(badR.values()),badR.most_common(6))
