import sys; sys.path.insert(0,'@BO3@/build/wf2/fpload'); from snapmem import Snap; import struct, numpy as np
S=Snap('fire')
for a in range(0x19d73c0,0x19d7a40,16): print('%x'%a, S.rd(a,16).hex(' ',4))
