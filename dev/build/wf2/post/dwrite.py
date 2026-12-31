"""dwrite.py [snap]: which materials write depth?  states of a material: +36, 8 bytes each: word 0 blend, word 1 depth and stencil; count v >> 10 & 15"""
from pool4 import *
G=pool(6)[0]; R=collections.defaultdict(lambda: collections.Counter()); X=collections.defaultdict(list)
for g in G:
    k=u(g+8); v=u(g+20); n=v>>10&15; s=u(g+36)
    if not s or not n: continue
    st=[u(s+8*i,2) for i in range(n)]
    reg='%02x'%(k>>24)
    for a,b in st: R[reg]['w1 %08x'%b]+=1
    X[reg].append((k&0xfff,g,st))
for r in sorted(R): print('region',r,'materials',len(X[r]),'index %x..%x'%(min(x[0] for x in X[r]),max(x[0] for x in X[r])),R[r].most_common(14))
print('--- transparent and decal range: materials with a state that writes depth')
n=0
for r in ('02','42','f2','01','00','03'):
    for k,g,st in sorted(X[r]):
        if any(b&1 for a,b in st) and k>=0xb40:
            n+=1
            if n<=70: print(r,'%x'%k,name(u(g)),['%08x %08x'%x for x in st],'flags %08x'%u(g+20),name(u(u(g+24)))[:60])
print(n)
