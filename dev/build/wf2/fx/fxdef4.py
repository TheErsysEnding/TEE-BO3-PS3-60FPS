"""fxdef4.py: the pools: name of the first items of every type"""
from fxlib import *; import numpy as np
S=snap(); u=S.u32
for t in range(0x60):
    w=[int(x) for x in S.words(0x14f2780+24*t,6)]
    if not w[0] or not S.ok(w[0],w[1]): continue
    n=[]
    for i in range(3,6):
        a=w[0]+w[1]*i
        if S.ok(a,4) and S.ok(u(a),60): n.append(S.cs(u(a),60)[:40])
    print('%02x'%t,[hex(x) for x in w[:5]],n)
