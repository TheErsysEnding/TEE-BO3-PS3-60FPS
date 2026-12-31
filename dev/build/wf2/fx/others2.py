from fxlib import *
S=snap(); u=S.u32
for a in (0x30d2037c,0x305e07b0,0x30d8755c,0x305b8bac):
    print('---- %x'%a)
    for o in range(-0xe0,0x90,32): print('%+05x '%o+' '.join('%08x'%int(x) for x in S.words(a+o,8)))
# who points into the 0x200 bytes in front of it?
R=[0x30d2037c,0x305e07b0,0x30d8755c]; import numpy as np
for b,l,_,_ in S.R:
    if b>=0xc0000000: continue
    w=np.frombuffer(S.arr(b,l&~3),'>u4')
    for a in R:
        k=np.nonzero((w>a-0x240)&(w<=a))[0]
        for i in k[:12]: print('%x: %x -> %x (%+x)'%(a,b+4*int(i),int(w[i]),int(w[i])-a))
