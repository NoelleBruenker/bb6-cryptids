import random, collections, sys, re
from macro import *
def tok(T):
    out=[];i=0
    while i<len(T):
        m=re.match(r'00((?:10)+)',T[i:])
        if m and (len(m.group(1))//2)%3==2:
            out.append('w'); i+=m.end(); continue
        if T.startswith('0010110',i): out.append('x'); i+=7; continue
        m=re.match(r'((?:10)+)',T[i:])
        if m: out.append('t%d'%((len(m.group(1))//2)%3)); i+=m.end(); continue
        out.append(T[i]); i+=1
    s=' '.join(out); s=re.sub(r'(w )+w','w+',s); s=re.sub(r'^w$','w+',s)
    return s
if __name__=='__main__':
  random.seed(int(sys.argv[1]))
  sh=collections.defaultdict(collections.Counter)
  for trial in range(int(sys.argv[2])):
    r=random.choice([3,3,6,6,9,12,15,18])
    ds=[random.choice([0,1,1,1,1,3,5]) for _ in range(random.randint(1,9))]
    st=('P',r,ds,'')
    for it in range(int(sys.argv[3])):
        try: nx=step(st)
        except Gap as g: sh['GAP'][str(g)[:30]]+=1; break
        sh[st[0]][tok(st[3])]+=1; st=nx
  for k,c in sh.items():
    print(k,len(c)); 
    for p,n in c.most_common(40): print('   ',n,p)
