import sys,random,json
sys.path.insert(0,'/home/claude/w/clos')
import macro4
from macro import Gap
random.seed(int(sys.argv[1]))
W=lambda n:'00'+'10'*n
def rT():
    toks=[]
    for _ in range(random.randint(1,4)):
        x=random.random()
        if x<0.6: toks.append(W(random.randint(1,13)))
        elif x<0.75: toks.append('0010110'+'10'*random.randint(0,3))
        else: toks.append('0'+'10'*random.randint(0,10))
    return ''.join(toks)+W(1)
states=[]
for i in range(int(sys.argv[2])):
    k=random.choice(['C','C','C','PC','Aw','Aw','Dp','Yg','Xw'])
    r=random.choice([3,6,9,12,15,18])
    ds=[random.randint(0,5) for _ in range(random.randint(0,6))]
    if k=='PC':
        ds=ds+[random.randint(1,5)]
    T=rT()
    if k=='Xw': T='1'+T if random.random()<.5 else T
    if k=='Dp' and random.random()<.3: T='10'+T
    states.append((k,r,ds,T))
res=[]
for st in states:
    s=st; out=None
    try:
        for i in range(300):
            s=macro4.step(s)
            if s[0]=='C': out=s; break
    except Gap as e: out='gap'
    except Exception as e: out='exc'
    res.append((st,out))
json.dump(res,open('/tmp/cmp/py.json','w'))
def lb(T): return '['+', '.join('true' if c=='1' else 'false' for c in T)+']'
L=['import MacroRunT','open H115779','def toC : Nat → MT → Option MT','  | 0, _ => none','  | f + 1, s => match mstep s with','    | some (s1, _) => if s1.k = .C then some s1 else toC f s1','    | none => none',
 'def show1 (s : MT) : String := match toC 300 s with','  | some t => toString t.r ++ " " ++ toString t.ds ++ " " ++ String.mk (t.T.map (fun b => if b then \'1\' else \'0\'))','  | none => "none"']
for c in range(0,len(states),250):
    L.append('def tests%d : List MT := ['%c)
    L.append(',\n'.join('  ⟨.%s, %d, %s, %s⟩'%(k,r,str(ds),lb(T)) for (k,r,ds,T) in states[c:c+250]))
    L.append(']')
    L.append('#eval (tests%d.map show1)'%c)
open('/tmp/cmp/Test.lean','w').write('\n'.join(L)+'\n')
