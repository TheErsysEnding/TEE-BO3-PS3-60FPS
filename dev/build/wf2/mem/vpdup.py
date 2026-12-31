"""vpdup.py snapshot: vertex programs of the map: which assets point to blocks (commands with a vertex program) with the same contents?"""
import sys, struct, hashlib, collections; sys.path[:0]=['@BO3@/build/wf2/mem','@BO3@/build/wf2/fpload']
from snapmem import Snap
import numpy as np
S=Snap(sys.argv[1]); rd=S.rd if hasattr(S,'rd') else S.b
P=struct.unpack('>40I',bytes(rd(0x14f2780,160)))
print([hex(x) for x in P[:12]])
