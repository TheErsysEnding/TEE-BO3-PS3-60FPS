"""wr40.py: places in the PPE code that write vertices of 40 bytes: stores with one base register at offsets o and o+40 (o = 16 colour, 20/24 texture, 28 = factor bytes) or a step of 40 between corners"""
import sys; sys.path.insert(0,'@BO3@/src'); sys.argv=['x']
from strref import *
import collections
ST={36:4,37:4,38:1,39:1,44:2,45:2,52:4,53:4,54:8,55:8,62:8}
F=collections.defaultdict(lambda: collections.defaultdict(set)); step=collections.defaultdict(int)
for i,w in enumerate(e.W):
    op=w>>26
    if op in ST:
        ra=w>>16&31; d=w&0xffff; d-=(d&0x8000)*2
        if op==62: d&=~3
        if ra not in(0,1,2): F[own(e.B+4*i)][ra].add((d,ST[op]))
    elif op==14 and (w&0xffff) in (40,80,160) and w>>16&31 not in(0,1): step[own(e.B+4*i)]+=1
    elif op==7 and (w&0xffff)==40: step[own(e.B+4*i)]+=1
out=[]
for f,R in F.items():
    for r,S in R.items():
        o={d for d,_ in S}
        # four corners: the word at 28 of at least two consecutive corners, together with colour and texture words of both
        for b in sorted(o):
            n=0
            while b+40*n in o: n+=1
            if n>=2 and all(any((b+40*k+q) in o for q in (-12,)) and any((b+40*k+q) in o for q in (-8,-4)) for k in range(n)): out.append((f,r,b,n)); break
        else:
            if step.get(f) and {16,20,28}<=o or step.get(f) and {16,24,28}<=o: out.append((f,r,'single',step[f]))
for x in sorted(set(out),key=str): print(hex(x[0]),'base r%d'%x[1],x[2:],'calls of it',[hex(own(c)) for c in e.calls.get(x[0],[])][:8])
print(len(set(x[0] for x in out)),'functions')
