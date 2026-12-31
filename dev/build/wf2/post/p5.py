"""p5.py [rec]: every draw of step 45: target, program, picture units that are on with all their words"""
import sys
from pm import *
rec=sys.argv[1] if len(sys.argv)>1 else 'frame1'; m=M(rec); s=best(m); base,slot,ng=m.h[14],m.h[15],len(NAMES); st=[]; n=-1; G={}
for a,me,V in walk(m,s):
    if isinstance(me,str): break
    if me>=0x20000: continue
    ni=me>>16; me&=0xffff
    if me==0x1800:
        k=(V[0]>>4&0xfffff)-base-slot*2*ng
        if 0<=k<2*ng:
            if k&1: st.pop() if st else 0
            else: st.append(k>>1)
            if k==90: n=0
    for i,v in enumerate(V):
        x=me if ni else me+4*i; G[x]=v
        if 45 in st and x==0x1808 and v==0:
            n+=1; g=lambda x: G.get(x,0); print('draw %d: scissor %dx%d clip %dx%d fmt %x off %x pitch %x off1 %x pitch1 %x target %x | FP %x ctl %x | write enable %x blend %x srgbw %x mrt %x'%(n-1,g(0x8c0)>>16,g(0x8c4)>>16,g(0x200)>>16,g(0x204)>>16,g(0x208),g(0x210),g(0x20c),g(0x218),g(0x21c),g(0x220),g(0x8e4),g(0x1d60),g(0x324),g(0x310),g(0x1fec),g(0x370)))
            for u in range(16):
                b=0x1a00+32*u
                if g(b+12)>>31: print('     unit %d: %x %08x wrap %08x ctl0 %08x remap %08x filter %08x rect %08x pitch %x'%(u,g(b),g(b+4),g(b+8),g(b+12),g(b+16),g(b+20),g(b+24),g(0x1840+4*u)))
