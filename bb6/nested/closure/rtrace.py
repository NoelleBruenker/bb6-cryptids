from s2 import tok
from macro import step, odds_split
# take a real run, find an inner nest, then print r/digit events from the previous nest onward
st=('P',18,[1]*5,'')
events=[]
for it in range(40000):
    if st[0]=='C':
        pre,ks=odds_split(st[2]); ntok=len(tok(st[3].rstrip('0')+'0')) if not st[3].startswith('0010110') else 'X'
        events.append((it,st[1],tuple(st[2]),ntok, st[3][:14], not pre))
    st=step(st)
# print r changes
prev=None
for e in events:
    if prev is None or e[1]!=prev[1] or e[5]:
        print(e[0],'r=',e[1],'digits',e[2][:12],len(e[2]),'tok',e[3],e[4],'WRAP' if e[5] else '')
    prev=e
