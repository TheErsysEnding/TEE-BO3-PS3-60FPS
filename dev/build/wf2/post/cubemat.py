"""material, program arguments and picture of the colour cube pass in the snapshots"""
import sys, struct; sys.path[:0] = ['@BO3@/build/wf2/fpload']
from snapmem import Snap
for sn in ('r20c', 'fire'):
    S = Snap(sn); u = S.u32; d = u(0x198714c); mat = u(d + 992); alt = u(0x198724c); print(sn, 'dvar struct %x material %x %s, default %x %s' % (d, mat, S.cs(u(mat), 80), alt, S.cs(u(alt), 80)))
    w = [int(x) for x in S.words(mat, 10)]; print('   material words', ' '.join('%08x' % x for x in w)); tx = w[7]; print('   texture table', ' '.join('%08x' % x for x in S.words(tx, 8)))
    im = u(tx + 12); print('   image %x' % im, ' '.join('%08x' % x for x in S.words(im, 24)))
    ts = w[6]; ent = S.rd(w[4], 37); ti = [k for k in range(37) if u(ts + 12 + 4 * k) and ent[k] != 255]; print('   techset %s, technique types %s' % (S.cs(u(ts), 80), ti))
    for k in ti[:2]:
        t = u(ts + 12 + 4 * k); W = [int(x) for x in S.words(t, 12)]; b = S.rd(t + 20, 8); n = sum(b[:4]); print('   technique %s words %s counts %s' % (S.cs(W[0], 60), ' '.join('%08x' % x for x in W), b.hex())); print('   program', ' '.join('%08x' % x for x in S.words(W[4], 4)), S.cs(u(W[4]), 80))
        for q in range(n): a = S.rd(W[11] + 8 * q, 8); print('      arg', a.hex(' ', 1), 'type %d stage %d dest %d index %d row %d rows %d' % (a[0], a[1], a[2] << 8 | a[3], a[4] << 8 | a[5], a[6], a[7]))
    for nm, x in (('bloom target 64c000', 0), ):
        pass
    st = 0x195b7f0; f = lambda a, n: ['%.5g' % x for x in struct.unpack('>%df' % n, S.rd(a, 4 * n))]
    for c in list(range(34, 37)) + list(range(108, 124)): print('      constant %d %s' % (c, f(st + 2048 + 16 * c, 4)))
