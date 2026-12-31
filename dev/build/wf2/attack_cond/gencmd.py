"""gencmd.py: which functions build commands of the 2D list (li rX,type ... stb rX,4(rY))"""
import struct
E = open('@BO3@/build/patch/zm_all10.elf', 'rb').read(); base = 0x10000; w = lambda a: struct.unpack_from('>I', E, a - base)[0]
fn = 0; G = {}
for a in range(0x3f0000, 0x420000, 4):
    x = w(a)
    if x >> 16 == 0xf821: fn = a
    if x >> 26 == 38 and x & 0xffff == 4:
        r = x >> 21 & 31
        for b in range(a - 4, a - 120, -4):
            y = w(b)
            if y >> 26 == 14 and y >> 21 & 31 == r:
                if y >> 16 & 31 == 0: G.setdefault(y & 0xffff, []).append(('%x' % a, '%x' % fn))
                break
for k in sorted(G): 
    if k < 40: print(k, G[k])
