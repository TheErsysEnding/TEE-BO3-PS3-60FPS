"""fbref.py offset...: code that builds (13 << 16) + offset (fields of the frame record) and what is done with it"""
import struct, sys, subprocess
E = open('@BO3@/build/patch/zm_all10.elf', 'rb').read(); base = 0x10000; w = lambda a: struct.unpack_from('>I', E, a - base)[0]
for o in sys.argv[1:]:
    off = int(o, 0); hi, lo = off >> 16, off & 0xffff; fn = 0
    for a in range(0x10200, 0xa3f000, 4):
        x = w(a)
        if x >> 16 == 0xf821: fn = a
        if x & 0xffff == lo and x >> 26 in (24, 14, 12, 32, 36, 34, 38, 40, 44):
            s = (x >> 21 & 31) if x >> 26 == 24 else (x >> 16 & 31)
            if any(w(b) >> 16 == (15 << 10 | s << 5) and w(b) & 0xffff == hi for b in range(a - 4, a - 160, -4)): 
                # next use as index register
                r = x >> 16 & 31 if x >> 26 == 24 else x >> 21 & 31; use = ''
                for b in range(a + 4, a + 80, 4):
                    y = w(b)
                    if y >> 26 == 31 and r in (y >> 16 & 31, y >> 11 & 31) and y >> 1 & 0x3ff in (23, 151, 87, 215, 266, 10, 279, 407, 535, 663): use = {23: 'lwzx', 151: 'stwx', 87: 'lbzx', 215: 'stbx', 279: 'lhzx', 407: 'sthx', 535: 'lfsx', 663: 'stfsx'}.get(y >> 1 & 0x3ff, 'add'); break
                print('%x: at %x in %x op %d %s' % (off, a, fn, x >> 26, use))
