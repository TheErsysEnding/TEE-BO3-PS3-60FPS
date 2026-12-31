"""dwrite2.py [snap]: depth write by technique for the materials behind the solid ones (+16 = table technique -> state)"""
from pool4 import *
G=pool(6)[0]; C=collections.defaultdict(collections.Counter); E=collections.defaultdict(list); lo=int('b4a',16)
for g in G:
    k=u(g+8); v=u(g+20); n=v>>10&15; s=u(g+36); t=rd(u(g+16),37)
    if (k&0xfff)<lo or k>>24 not in (2,0x42,0xf2,3,1): continue
    ts=u(g+24); T=u(ts+12,37)
    for i in range(37):
        if T[i] and t[i]!=255:
            a,b=u(s+8*t[i],2); C[i][b&1]+=1
            if b&1: E[i].append((name(u(g)),k>>24,k&0xfff,'%08x %08x'%(a,b)))
for i in sorted(C): print('technique',i,dict(C[i]),E[i][:4] if C[i][1] and len(E[i])<60 else len(E[i]))
