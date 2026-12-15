import re
def tokabs(T):
    out=[]; i=0
    for _ in range(3):
        m=re.match(r'0010110((?:10)*)|00((?:10)+)|0((?:10)*)|1',T[i:])
        if not m or m.end()==0: out.append('end' if not T[i:].strip('0') else '?'); break
        g=m.group(0)
        if g.startswith('0010110'): out.append('X%d'%(len(m.group(1))//2))
        elif m.group(2) is not None: n=len(m.group(2))//2; out.append('W%d'%n if n<3 else 'W(%d)'%(n%3))
        elif g=='1': out.append('1')
        else: h=len(m.group(3))//2; out.append('H%d'%h if h<3 else 'H(%d)'%(h%3))
        i+=m.end()
        if not T[i:].strip('0'): out.append('end'); break
    return tuple(out)
