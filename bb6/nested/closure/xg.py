import re
W=r'(?:00(?:10)+)'
def words(rr):
    s=rr+'0'
    m=re.fullmatch(r'((?:10)+|10110)('+W+r'*)0*',s)
    if not m: return None
    return (m.group(1), [len(w)//2-1 for w in re.findall(W,m.group(2))])
