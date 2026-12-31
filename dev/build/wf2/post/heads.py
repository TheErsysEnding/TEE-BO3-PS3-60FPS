"""heads of the 49 fixed programs: registers in the head (b2), control word, registers really used"""
import sys; sys.path.insert(0, '@BO3@/build/wf2/fpload'); sys.path.insert(0, '@BO3@/src')
from pm import *; import fpdis
from snapmem import Snap
S = Snap('r20c'); m = M('frame1', None); w = S.words(0x13afa40, 4 * 4096); C = {}
for a, st, k, G, x in full(m):
    if k == 'DRAW' and G.get(0x8e4, 0) & 3 == 1: C.setdefault(G[0x8e4] & ~3, set()).add(G[0x1d60])
for i in range(4096):
    e = [int(x) for x in w[4 * i:4 * i + 4]]
    if e[3] & 0x80 and S.ok(e[1], 16):
        h = S.rd(e[1], 16); b = m.rd(e[2], ((e[3] >> 16) + 1) * 16); L, K, R = fpdis.dec(b); mx = 0
        print('%x %-44s chip %x quads %3d head %s regs head %d used %s instr %d ctl %s flags %04x' % (0x13afa40 + 16 * i, S.cs(e[0], 60), e[2], (e[3] >> 16) + 1, h.hex(' ', 4), h[2], max(R) + 1 if R else 0, len(L), ['%x' % c for c in C.get(e[2] & 0xfffffff, ())], e[3] & 0xffff))
