import random, re, sys, collections
from macro import *
Wm=r'00(?:101010)*1010'; F=r'00(?:101010)*10'; X=r'0010110(?:101010)*'; T1=r'(?:101010)*10'
TC=r'(?:(?:%s|%s)(?:%s)*)*(?:%s|(?:%s)+)'%(X,F,Wm,F,Wm)
G={'C':TC,'PC':TC,'Aw':'(?:%s)?'%TC,'Yg':r'(?:0%s(?:%s)*%s|0)'%(T1,Wm,TC),
   'Xw':r'%s(?:%s)*%s'%(T1,Wm,TC),'Dp':'','P':'','Q':''}
def inv(st):
    k,r,ds,T=st
    dsok = (len(ds)>=1) if k in ('Q','P') else (len(ds)>=1 or r>=6) if k=='C' else True
    return r%3==0 and r>=3 and dsok and re.fullmatch(G[k],T) is not None
def rw(): return '00'+'101010'*random.randint(0,3)+'1010'
def rf(): return '00'+'101010'*random.randint(0,3)+'10'
def rx(): return '0010110'+'101010'*random.randint(0,3)
def rtc():
    out=''
    for _ in range(random.randint(0,3)):
        out+=random.choice([rx,rf])()+''.join(rw() for _ in range(random.randint(0,2)))
    return out+random.choice([rf(), ''.join(rw() for _ in range(random.randint(1,3)))])
def rand_state(kind):
    r=random.choice([3,3,6,9,12,15,18]); ds=[random.choice([0,1,1,2,3,4,5]) for _ in range(random.randint(1,6))]
    t1='101010'*random.randint(0,3)+'10'; wm=''.join(rw() for _ in range(random.randint(0,2)))
    T={'C':rtc(),'PC':rtc(),'Aw':random.choice([rtc(),'']),'Yg':random.choice(['0'+t1+wm+rtc(),'0']),
       'Xw':t1+wm+rtc(),'Dp':'','P':'','Q':''}[kind]
    return (kind,r,ds,T)
if __name__=='__main__':
  random.seed(int(sys.argv[1])); gaps=collections.Counter(); out=collections.Counter(); ok=0
  for _ in range(int(sys.argv[2])):
      kind=random.choice(['C','PC','Aw','Yg','Xw','Dp','P','Q'])
      st=rand_state(kind); assert inv(st),st
      try: nx=step(st)
      except Gap as g: gaps[kind+':'+str(g)[:50]]+=1; continue
      if inv(nx): ok+=1
      else: out[(kind,nx[0],nx[3][:30])]+=1
  print('ok',ok); print('gaps',gaps.most_common(10)); print('out',out.most_common(10))
  