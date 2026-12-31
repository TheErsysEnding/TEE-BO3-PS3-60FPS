"""st40.py: every function that builds the address of the 2D target record (1987520): which offsets of it are read / written behind it (follows the register for 60 instructions)"""
import struct
E = open('@BO3@/build/patch/zm_all10.elf', 'rb').read(); base = 0x10000; w = lambda a: struct.unpack_from('>I', E, a - base)[0]
O = {32: 'lwz', 34: 'lbz', 36: 'stw', 38: 'stb', 40: 'lhz', 44: 'sth', 48: 'lfs', 52: 'stfs', 33: 'lwzu', 37: 'stwu', 58: 'ld', 62: 'std'}
for a in range(0x10200, 0xa3f000, 4):
    x = w(a)
    if x >> 26 in (12, 13, 14) and x & 0xffff == 29984:
        r = x >> 21 & 31; s = x >> 16 & 31; hit = {}
        # the lis of the source within 40 instructions before
        ok = any(w(b) >> 16 == (15 << 10 | s << 5) and w(b) & 0xffff == 408 for b in range(a - 4, a - 200, -4))
        if not ok: continue
        for b in range(a + 4, a + 1200, 4):
            y = w(b); op = y >> 26
            if op in O and y >> 16 & 31 == r:
                d = y & 0xffff; d -= (d & 0x8000) << 1
                if 0 <= d < 256: hit.setdefault((O[op], d), []).append('%x' % b)
            if op in (14, 15, 32, 12, 13) and y >> 21 & 31 == r: break
            if op == 24 and y >> 16 & 31 == r: break
            if y == 0x4e800020: break
        print('%x r%d' % (a, r), {k: v[:4] for k, v in sorted(hit.items(), key=lambda q: q[0][1])})
