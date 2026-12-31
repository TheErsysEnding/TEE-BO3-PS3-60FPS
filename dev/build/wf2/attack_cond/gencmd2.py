"""gencmd2.py: the function that opens a command (stores length +0 and type +4) and its callers with their type and length"""
import struct
E = open('@BO3@/build/patch/zm_all10.elf', 'rb').read(); base = 0x10000; w = lambda a: struct.unpack_from('>I', E, a - base)[0]
fn = 0; C = []
for a in range(0x3b0000, 0x440000, 4):
    x = w(a)
    if x >> 16 == 0xf821: fn = a
    if x >> 26 == 38 and x & 0xffff == 4:
        s = x >> 16 & 31
        # a stw rN,0(same base) near
        if any(w(b) >> 26 == 36 and w(b) & 0xffff == 0 and w(b) >> 16 & 31 == s for b in range(a - 40, a + 44, 4)): C.append((a, fn))
print([('%x' % a, '%x' % f) for a, f in C])
