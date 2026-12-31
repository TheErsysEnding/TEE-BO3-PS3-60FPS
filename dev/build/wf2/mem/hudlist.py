"""hudlist.py snap..: the list of display commands (handler loop 3c695c) in a snapshot of the running game"""
import sys, struct, collections; sys.path.insert(0, '@BO3@/build/wf2/fpload')
from snapmem import Snap
def walk(S, p, n=2000):
    r = []
    while len(r) < n:
        sz, i, t = S.u32(p), S.u8(p + 4), S.u8(p + 5)
        if not i: r.append((p, 0, 0, 0, b'')); break
        r.append((p, sz, i, t, S.rd(p, min(sz, 0x20)))); p += sz
        if not 0 < sz < 0x20000 or i > 30: r.append((p, -1, 0, 0, b'')); break
    return r
OFS = {21: 0xe, 22: 0x12, 24: 0xe}
if __name__ == '__main__':
    for name in sys.argv[1:]:
        S = Snap(name); d = S.u32(0x1947d00); print('==', name, 'data', hex(d))
        L = [0x1997400, 0x1a8ac80]
        for d in L:
            if not 0x10000 < d < 0x40000000 or not S.ok(d + 0xdaae0, 4): continue
            p = S.u32(d + 0xdaae0)
            if not p or not S.ok(p, 16): print(' data', hex(d), 'list', hex(p)); continue
            r = walk(S, p); print(' data', hex(d), 'list', hex(p), 'commands', len(r), 'kinds', dict(collections.Counter(x[2] for x in r)))
            for a, sz, i, t, b in r:
                if i in OFS:
                    o = OFS[i]; st = (b[o], b[o + 1])
                    if st != (0, 0) or '-v' in sys.argv: print('   %x size %4x kind %2d type %2x  stencil number %x flags %02x  %s' % (a, sz, i, t, st[0], st[1], b.hex(' ', 4)))
                elif i == 4: print('   %x size %4x kind  4 CLEAR %s' % (a, sz, b.hex(' ', 4)))
