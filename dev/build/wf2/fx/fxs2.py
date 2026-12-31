"""fxs2.py snapshot: lists of the effect drawing at 16ac790"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/fpload'); from snapmem import Snap; import struct, numpy as np
S=Snap(sys.argv[1] if len(sys.argv)>1 else 'fire'); B=0x16ac790
def h(o,n,r=16):
    b=S.rd(B+o,n)
    for k in range(0,n,r): print('+%05x'%(o+k),b[k:k+r].hex(' ',4))
print('counters'); h(0x4cd00,0x20)
print('+0'); h(0,0x20)
print('+100'); h(0x100,0x100)
print('+4100'); h(0x4100,0x320)
print('+8100'); h(0x8100,0x100)
print('+48100'); h(0x48100,0x60)
print('+4a100'); h(0x4a100,0x40)
print('+4c100'); h(0x4c100,0x60)
print('+4c500'); h(0x4c500,0x60)
