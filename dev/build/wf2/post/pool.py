"""which pool entries (pixel shader assets) point to the fixed programs of the post-processing; their neighbours, control word, material pointers"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/fpload'); sys.path.insert(0, '@BO3@/src')
from snapmem import *
S = Snap('r20c'); w = S.words(0x13afa40, 4 * 4096)
want = [0x31c7840, 0x31dc980, 0x31fcf40, 0x31dbc00, 0x31dbe00, 0x31dbf80, 0x31dbe80, 0x31dcb40, 0x31dcd00, 0x34e4000, 0x32ca000, 0x3220180]
for i in range(4096):
    e = [int(x) for x in w[4 * i:4 * i + 4]]
    for v in want:
        if any((x & 0x0ffffff0) == v or x == v or x == v + 0xc0000000 for x in e): print('%x' % (0x13afa40 + 16 * i), ' '.join('%08x' % x for x in e), S.cs(e[0], 60) if S.ok(e[0], 60) else '')
for a in (0x1987204, 0x1987220, 0x1987218, 0x1987228, 0x1987224, 0x198722c, 0x1987230, 0x198723c, 0x1987238, 0x1987244, 0x1987150, 0x1987140, 0x197714c + 0):
    m = S.u32(a)
    if S.ok(m, 40): q = [int(x) for x in S.words(m, 10)]; print('%x -> %x' % (a, m), S.cs(q[0], 60) if S.ok(q[0], 60) else '', ' '.join('%08x' % x for x in q))
