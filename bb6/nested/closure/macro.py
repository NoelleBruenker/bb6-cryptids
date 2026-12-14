import re, sys
from fz import TR, enc
def raw(r): return '1'*r
def L_enc(r,ds): return raw(r)+enc(ds)
# config = (leftstr, state, headsym+right string)  head reads right[0]
def cfg(kind, r, ds, R=''):
    E=L_enc(r,ds)
    if kind=='C':  return (E,'D','0'+R)
    if kind=='PC': return (E[:-5]+'111','A',R)
    if kind=='Aw': return (E+'0111','A',R)
    if kind=='Dp': return (E+'0111','D',R)
    if kind=='Yg': return (E+'01110','F',R)
    if kind=='Xw': return (E+'011','E',R)
    if kind=='P':  return (E+'01','B','')
    if kind=='Q':  return (E+'01111','B','')
class Gap(Exception): pass
def odds_split(ds):
    i=len(ds)
    while i>0 and ds[i-1]%2==1: i-=1
    return ds[:i], [(d-1)//2 for d in ds[i:]]
def stepD(E,c,ks):
    E=list(E)
    for k in ks:
        E=E+[c+1]+[0]*(2*k); c=0
    return E+[c+1]
def modR(ks,T): return ''.join('00'+'10'*(3*k+2) for k in ks)+T
def step(st):
    kind,r,ds,T=st
    if kind=='P': return ('C',r,ds,'0010')
    if kind=='Q':
        if not ds: raise Gap('Q empty')
        return ('P',r,ds[:-1]+[ds[-1]+1,0],'')
    if kind=='Xw':
        if not T.startswith('1'): raise Gap('X no 1')
        return ('C',r,ds,'001'+T[1:])
    if kind=='Dp':
        if not (T+'0').startswith('0'): raise Gap('Dp')
        return ('C',r,ds,'0010'+T[1:])
    if kind=='Yg':
        t=T+'000'
        if t.startswith('00'): return ('C',r,ds,'001010'+T[2:])
        if t.startswith('010'): return ('C',r,ds,'0010110'+T[3:])
        raise Gap('Y '+T[:6])
    if kind=='C':
        pre,ks=odds_split(ds)
        if pre:
            b=pre[-1]; Y=pre[:-1]
            if Y:
                a=Y[-1]; Y=Y[:-1]
                if b==0: return ('PC',r,stepD(Y,a+1,ks),T)
                i=(b-2)//2; return ('PC',r,stepD(Y+[a+1]+[0]*(2*i+1),0,ks),T)
            else:
                if b==0: return ('PC',r+6,stepD([],-1,ks)[:-1] if False else rawD(ks),T)
                i=(b-2)//2; return ('PC',r+3,stepD([0]*(2*i+1),0,ks),T)
        # all odd
        if r==3 and ks: return ('PC',3,stepD([0]*(2*ks[0]+2),0,ks[1:]),T)
        if r>=9 and (r-9)%6==0: j=(r-9)//6; return ('PC',3,stepD([0]*(2*j+3),0,ks),T)
        if r>=6 and (r-6)%6==0:
            full='0'+modR(ks,T)
            if (full+'0000').startswith('0001'):
                j=(r-6)//6; return ('Yg',3,[0]*(2*j+1),full[4:])
        raise Gap('left end r=%d ks=%s'%(r,ks[:3]))
    if kind in ('PC','Aw'):
        S=ds+[1] if kind=='Aw' else ds
        t=T+'0'*12
        if kind=='Aw' and T.strip('0')=='': return ('Q',r,ds,'')
        m=re.match(r'00((?:101010)*)1010',t)
        if m and not re.match(r'00(?:101010)*101010',t[:m.end()]) :
            pass
        if kind=='Aw' and T.rstrip('0')=='01': return ('C',r,ds,'001010101')
        if kind=='Aw' and t.startswith('01'):
            mh=re.match(r'0((?:10)+)00((?:10)+)',t)
            if mh and (len(mh.group(1))//2)%3==2:
                h=len(mh.group(1))//2; mm=len(mh.group(2))//2
                return ('C',r,ds+[1]+[0]*(2*(h//3)),('00'+'10'*(mm+1)+T[mh.end():]).rstrip('0') if T[mh.end():].strip('0') else '00'+'10'*(mm+1))
        # longest-first exact word size
        m=re.match(r'00((?:10)+)',t)
        if m:
            n=len(m.group(1))//2; rest=t[m.end():]
            if n%3==2: return ('Aw',r,S+[0]*(2*(n//3)),T[m.end():])
            if n%3==0 and rest.startswith('0'): return ('Dp',r,S+[0]*(2*(n//3-1))+[0],T[m.end()+1:])
            if n%3==1 and n>1 and T[m.end():].strip('0')=='': return ('C',r,S+[0]*(2*(n//3)),'0010')
            if n%3==1 and rest.startswith('001'):
                return ('Yg',r,S+[0]*(2*(n//3)),T[m.end()+3:]) if n>1 or True else None
            # half words: word n=1 then 0 (10)^h ...
            if n==1 and rest.startswith('0'):
                mh=re.match(r'0((?:10)*)',rest); h=len(mh.group(1))//2; after=rest[mh.end():]
                base=m.end()+mh.end()
                if h%3==0 and after.startswith('0'): return ('Dp',r,S+[0]*(2*(h//3)),T[base+1:])
                if h%3==1 and after.startswith('0010'):
                    # half_1: ...(101010)^k 1 0 0 0 1 0 R -> Yw(S++[0]++0^2k) R = Yg(.., '0'+R)
                    return ('Yg',r,S+[0]+[0]*(2*(h//3)),'0'+T[base+4:])
                if h%3==2: return ('Aw',r,S+[0]+[0]*(2*(h//3)),T[base:])
            if t.startswith('00101') and t[5]=='1': return ('Xw',r,S,T[5:])
            if t.startswith('001') and T[3:].strip('0')=='' and kind=='PC': return ('P',r,S,'')
        raise Gap(kind+' T='+T[:24])
def rawD(ks):
    if not ks: return []
    return stepD([0]*(2*ks[0]),0,ks[1:])
