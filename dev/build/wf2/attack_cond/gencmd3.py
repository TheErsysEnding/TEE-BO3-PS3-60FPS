"""gencmd3.py: every caller of 410900 (opens a command of the 2D list) with type and size, and the callers of these functions"""
import struct, collections
E = open('@BO3@/build/patch/zm_all10.elf', 'rb').read(); base = 0x10000; w = lambda a: struct.unpack_from('>I', E, a - base)[0]
fn = 0; C = collections.defaultdict(list); F = []; CALL = collections.defaultdict(list)
for a in range(0x10200, 0xa3f000, 4):
    x = w(a)
    if x >> 16 == 0xf821: fn = a
    if x >> 26 == 18:
        t = a + ((x & 0x3fffffc) - ((x & 0x2000000) << 1)); CALL[t].append((a, fn))
for a, f in CALL[0x410900]:
    r3 = r4 = '?'
    for b in range(a - 4, max(f, a - 120), -4):
        y = w(b)
        if y >> 26 == 14 and y >> 16 & 31 == 0:
            if y >> 21 & 31 == 3 and r3 == '?': r3 = y & 0xffff
            if y >> 21 & 31 == 4 and r4 == '?': r4 = y & 0xffff
        if y >> 26 == 18 and y & 1: break
    print('type %s size %s at %x in %x | called from %s' % (r3, r4, a, f, ' '.join('%x(%x)' % q for q in CALL[f][:14]) + (' ...%d' % len(CALL[f]) if len(CALL[f]) > 14 else '')))
