import sys,re
def enc(s, head=None):
    # tokens: c=1110, a=10, then RLE leftovers
    out=[];i=0;n=len(s)
    while i<n:
        if head is not None and i==head: out.append("<H>")
        if s.startswith("1110",i) and (head is None or not (i<head<i+4)): out.append("c"); i+=4; continue
        if s.startswith("10",i) and (head is None or not (i<head<i+2)): out.append("a"); i+=2; continue
        out.append(s[i]); i+=1
    # compress runs of same token
    res=[];j=0
    while j<len(out):
        k=j
        while k<len(out) and out[k]==out[j]: k+=1
        res.append(out[j] if k-j==1 else "%s^%d"%(out[j],k-j)); j=k
    return " ".join(res)
for line in sys.stdin:
    p=line.split()
    if p[0]=="HALT": print(line);continue
    t,st,h,tp=p; h=int(h)
    print(t,st,enc(tp[:h])+" %s> "%st+enc(tp[h:]))
