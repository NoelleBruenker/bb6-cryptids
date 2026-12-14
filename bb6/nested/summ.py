import re,sys
for line in open(sys.argv[1]):
    if not (line.startswith('cycle') or ' ev N' in line or ' ev C9' in line): continue
    def rep(m):
        s=m.group(1)
        if s.startswith('H['):
            return '^T%d'%(s.count('2^('))
        if len(s)>7: return '^i%d'%(int(s).bit_length())
        return '^'+s
    l=re.sub(r'\^(H\[[^\]]*\]?|\d+)',rep,line.rstrip())
    print(l[:260])
