"""pools.py: the three pools (one per picture in flight) of the effect corners and indices in the memory copies of the running game: how much is used, how much fits"""
import sys, struct; sys.path[:0] = ['@BO3@/build/wf2/fpload']
from snapmem import Snap
for name in sys.argv[1:] or ('fire', 'r20c', 'r20'):
    try: S = Snap(name)
    except Exception as e: print(name, e); continue
    g = S.u32(0xe0be58); print(name, 'base %x' % g, 'pool in use %x' % S.u32(g + 0xca210), 'picture number', S.u32(0x1c0da20 - 0x0) if 0 else '')
    for i in range(3):
        b = bytes(S.rd(0x1b8da30 + 48 * i, 48)); w = struct.unpack('>12I', b); print('  ', i, ' '.join('%08x' % x for x in w), '| indices used %d of %d | corners used %d of %d (%d bytes each)' % (w[1], w[2], w[5] // max(1, w[9] & 0xffff), w[6] // max(1, w[9] & 0xffff), w[9]))
