"""spk.py: which SPE programs contain the flipbook calculation (constant 0.001 = 3a83126e, or a conversion with 8 bits of fraction)"""
import sys; sys.path.insert(0,'@BO3@/src')
from spemods import *
import struct
for n,t,p,s,z,rec,c in sorted(mods()):
    if not s: continue
    b=e.f[e.o(s):e.o(s)+z]; w=struct.unpack('>%dI'%(len(b)//4),b[:len(b)&~3]); A=[4*i for i,x in enumerate(w) if x&0xffffff80==0x411d4180]; F=[4*i for i,x in enumerate(w) if x>>22==0x1d8 and (x>>14&255)==173-8]; K=[4*i for i,x in enumerate(w) if x==0x3a83126e]
    if A or F or K or n.startswith('fx'): print('%-30s'%n,hex(s),z,'0.001 built at',[hex(x) for x in A],'as data',[hex(x) for x in K],'cflts 8 at',[hex(x) for x in F])
