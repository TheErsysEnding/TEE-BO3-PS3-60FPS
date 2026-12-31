"""materials of the post-processing: programs and arguments (snapshot r20c)"""
import sys, struct; sys.path[:0] = ['@BO3@/build/wf2/fpload']
from snapmem import Snap
S = Snap('r20c'); u = S.u32
for ad in [int(x, 16) for x in sys.argv[1:]] or (0x1987150, 0x1987140, 0x1987230, 0x198723c, 0x1987238, 0x1987244, 0x1987204, 0x1987220, 0x1987218, 0x1987228, 0x1987224, 0x198722c):
    mat = u(ad)
    if not S.ok(mat, 40): print('%x -> %x no material' % (ad, mat)); continue
    w = [int(x) for x in S.words(mat, 10)]; ts = w[6]; ent = S.rd(w[4], 37); ti = [k for k in range(37) if u(ts + 12 + 4 * k) and ent[k] != 255]; print('%x material %x %s, techset %s, types %s' % (ad, mat, S.cs(w[0], 60), S.cs(u(ts), 60), ti)); seen = set()
    for k in ti:
        t = u(ts + 12 + 4 * k); W = [int(x) for x in S.words(t, 12)]; b = S.rd(t + 20, 8); n = sum(b[:4])
        if W[4] in seen: continue
        seen.add(W[4]); pe = [int(x) for x in S.words(W[4], 4)]; ve = [int(x) for x in S.words(W[3], 4)]; print('   type %d pixel program %s head %x chip %x len %x; vertex program %s' % (k, S.cs(pe[0], 60), pe[1], pe[2], pe[3], ' '.join('%08x' % x for x in ve)))
        for q in range(n): a = S.rd(W[11] + 8 * q, 8); print('      type %d %s dest %d index %d row %d rows %d' % (a[0], 'pixel ' if a[1] else 'vertex', a[2] << 8 | a[3], a[4] << 8 | a[5], a[6], a[7]) if a[0] == 4 else '      type %d %s %s' % (a[0], 'pixel ' if a[1] else 'vertex', a[2:].hex()))
