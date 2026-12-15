import sys,re,random
from tm import *
WRE=re.compile(r'00((?:10)+)(?=0|$)'); DRE=re.compile(r'0(1+)(?=0|$)')
def toks(s,head):
    out=[]; m=re.match(r'1+',s); out.append(('r',m.end())); i=m.end(); n=len(s)
    while i<n:
        m=WRE.match(s,i)
        if m and not (i<=head<m.end()): out.append(('w',len(m.group(1))//2)); i=m.end(); continue
        m=DRE.match(s,i)
        if m and not (i<=head<m.end()):
            L=len(m.group(1))
            if L%3==2: out.append(('d',(L-2)//3)); i=m.end(); continue
        out.append(('c', ('<%s>'%s[i]) if i==head else s[i])); i+=1
    # trailing zeros strip
    while out and out[-1]==('c','0'): out.pop()
    return out
def split(tk, st):
    r=tk[0][1]; i=1; ds=[]
    while i<len(tk) and tk[i][0]=='d': ds.append(tk[i][1]); i+=1
    g=[]
    while i<len(tk) and tk[i][0]!='w':
        t=tk[i]; g.append(t[1] if t[0]=='c' else '%s%d'%t); i+=1
    fuel=[t[1] if t[0]=='w' else '%s%s'%t for t in tk[i:]]
    return r,ds,st+':'+''.join(map(str,g)),fuel
