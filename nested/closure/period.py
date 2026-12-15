import sys,random,collections
sys.argv=['x','12','4','10','1','14']
import a2tree5 as a
def leaves(j,h):
    out=[]; stack=[()]
    while stack:
        ws=stack.pop(); v,mL=a.verdict(j,h,ws)
        if v=='need':
            if len(ws)>=14: continue
            nx=sum(1 for t in ws if t[0]=='X'); last2=ws[-2:]
            for t in a.NS+[('R',k) for k in range(3,11)]:
                if t[0]=='X' and nx>=1: continue
                if t==('W',2) and (last2==(('W',2),('W',2)) or (ws and ws[-1][0]=='R')): continue
                if t[0]=='R' and ws and (ws[-1]==('W',2) or ws[-1][0]=='R'): continue
                stack.append(ws+(t,))
        else: out.append((ws,v))
    return out
if __name__=='__main__':
    random.seed(3); R=collections.Counter(); bad=[]
    for j in (0,1):
      for h in range(0,6):
        L=leaves(j,h)
        for ws,v in L:
            idx=[i for i,t in enumerate(ws) if (t[0]=='W' and t[1]>=8) or (t[0]=='X' and t[1]>=2) or (t[0]=='R' and t[1]>=6)]
            for i in idx:
                for d in (3,6,30):
                    t=ws[i]; w2=ws[:i]+((t[0],t[1]+d),)+ws[i+1:]
                    v2,_=a.verdict(j,h,w2)
                    ok = (v2==v) or (v2=='need' and v=='ok')
                    R[(t[0],'same' if v2==v else v2)]+=1
                    if v2 not in (v,'need'): bad.append((j,h,ws,i,d,v,v2))
        # also h -> h+3 for leaves
        for ws,v in L[:2000]:
            if h>=3:
                v2,_=a.verdict(j,h+3,ws); R[('h',v2==v)]+=1
    print(R); print(bad[:10])
    
