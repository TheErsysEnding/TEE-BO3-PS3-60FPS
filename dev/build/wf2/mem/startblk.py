"""startblk.py rec: the start state of the chip as the game's library writes it once (command block at the begin of the main memory), as text"""
import sys, struct; sys.path.insert(0, '@BO3@/build/wf2/mem')
from frame import *
m = Mem(sys.argv[1]); a = 0x30000000; end = 0x30001200; out = []; z = 0
while a < end:
    w = m.u(a)
    if w == 0: a += 4; z += 1; continue
    if w & 0xe0000003 == 0x20000000 or w & 3: out.append('%08x jump/call %08x' % (a, w)); a += 4; continue
    if w == 0x20000: out.append('%08x return' % a); a += 4; continue
    c = w >> 18 & 0x7ff; V = m.words(a + 4, c)
    out.append('%08x %s%04x x%d  %s' % (a, 'NI ' if w & 0x40000000 else '', w & 0x1fffc, c, ' '.join('%x' % v for v in V[:20]) + (' ...' if c > 20 else ''))); a += 4 + 4 * c
print('\n'.join(out))
