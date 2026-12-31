"""cmdmem.py: how much of the command memory of each picture is used (snapshot r20 and recordings), which part is still zero / unchanged"""
import sys; sys.path.insert(0,'@BO3@/build/wf2/shadow'); import view as V, struct, numpy as np
print('1b7e4e0:',[hex(V.w(0x1b7e4e0+4*i)) for i in range(16)]); print('2552440:',[hex(V.w(0x2552440+4*i)) for i in range(20)]); print('2552200:',[hex(V.w(0x2552200+4*i)) for i in range(16)])
