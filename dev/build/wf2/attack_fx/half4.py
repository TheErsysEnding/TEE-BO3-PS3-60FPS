"""half4.py: PPE functions that write a vertex of the effect kind: colour word at d-4, texture pair(s) at d.. (sth or stw), factor word at d+8, position floats at d-20.."""
import sys; sys.path.insert(0,'@BO3@/src'); sys.argv=['x']
from strref import *
import collections
W=e.W; F=collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(set)))
for i,w in enumerate(W):
    op=w>>26; ra=w>>16&31; d=w&0xffff; d-=(d&0x8000)*2
    if op in(36,37,38,39,44,45,52,53,54,55,62) and ra!=2: F[own(e.B+4*i)][ra][{36:'w',37:'w',38:'b',39:'b',44:'h',45:'h',52:'f',53:'f',54:'d',55:'d',62:'x'}[op]].add(d if op!=62 else d&~3)
    elif op==31 and (w>>1&0x3ff) in(151,407,215,663,695,231,487): pass
n=0
for f,R in sorted(F.items()):
    for r,K in R.items():
        for d in sorted(K['h']):
            if {d,d+2}<=K['h'] and ((d-4) in K['w'] or {d-4,d-3,d-2,d-1}<=K['b']) and ({d+8} & K['w'] or {d+8,d+9,d+10}<=K['b'] or {d+4} & K['w']) and any((d-20+q) in K['f']|K['w'] for q in (0,4,8)):
                print(hex(f),'r%d'%r,'d',d,'h',sorted(K['h'])[:12],'w',sorted(K['w'])[:16],'called',[hex(own(c)) for c in e.calls.get(f,[])][:6]); n+=1; break
print(n)
