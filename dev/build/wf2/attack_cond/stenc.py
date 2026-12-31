"""stenc.py: all places of the program that write the stencil registers of the chip (328 test, 32c mask, 330 function, 33c operations) or build a clear; and the functions they lie in"""
import struct, re, subprocess
E = open('@BO3@/build/patch/zm_all10.elf', 'rb').read(); base = 0x10000; w = lambda a: struct.unpack_from('>I', E, a - base)[0]
R = {}
fn = 0
for a in range(0x10200, 0xa3f000, 4):
    x = w(a)
    if x >> 16 == 0xf821: fn = a                      # stdu r1,..
    if x >> 26 == 24 and x & 0xffff in (0x328, 0x32c, 0x330, 0x33c, 0x1d94, 0x1d8c) and 0x3a0000 <= a < 0x450000: R.setdefault(x & 0xffff, []).append((a, fn))
for k, v in sorted(R.items()): print('%x' % k, ['%x (in %x)' % q for q in v])
