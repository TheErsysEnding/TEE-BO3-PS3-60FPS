"""cnt1.py: who uses the counter of effect surfaces (frame data + d5a28) and the list (+40000): instructions with the low half 5a28 in the main program; the same number in SPE code (iohl 23080)"""
import struct, numpy as np, sys; sys.path.insert(0, '@BO3@/src'); sys.argv = ['x']
import d
b = open('@BO3@/build/patch/zm_all10.elf', 'rb').read(); W = np.frombuffer(b[:0xdb36cc & ~3], '>u4'); I = np.nonzero((W & 0xffff) == 0x5a28)[0]
for i in I:
    a = 0x10000 + 4 * int(i); op = int(W[i]) >> 26
    if op in (12, 13, 14, 15, 24, 25, 32, 34, 36, 38, 58, 62): print('PPE %x' % a, d.rng(a, a + 4)[0][1] if isinstance(d.rng(a, a + 4), list) else list(d.rng(a, a + 4))[0][1])
J = np.nonzero((W >> 7 & 0xffff) == 23080)[0]
for i in J: print('maybe SPE (iohl) %x %08x' % (0x10000 + 4 * int(i), int(W[i])))
