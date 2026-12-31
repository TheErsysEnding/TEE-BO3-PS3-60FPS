"""lines.py snap jobname image.bin lo hi: runs the whole picture with the new program; which lines does it keep, and does anything that runs in this picture (main thread, all SPE jobs) change one of them?"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf1/spe_ents/sim'); from sim import *
sn, JN, img = sys.argv[1:4]; lo, hi = int(sys.argv[4], 16), int(sys.argv[5], 16); S = Sim(sn, order='lazy', skip=['entity_offload_spu']); m = S.m; real = S.spu; NEW = 0x41200000; b = open(img, 'rb').read(); m.map(NEW, 0x100000); m.write(NEW, b); LN = collections.Counter(); PUT = []; OUT = D + 'sim/out/spulog.bin'
def spu(j, prog, size, a):
    m.call(SPUOPT, 1)
    r = real(j, NEW, len(b), a) if S.name(j) == JN else real(j, prog, size, a)
    m.call(SPUOPT, 2); L = open(OUT, 'rb').read()
    for i in range(0, len(L), 32):
        k, sz, ea, pc, r0, t, ls, up = struct.unpack_from('<8I', L, i)
        if k in (1, 3): PUT.append((ea, sz, S.name(j)))
        if S.name(j) == JN and k == 0 and lo <= ls < hi: LN[ea & ~127] += 1
    return r
S.spu = spu; m.keep(); r = S.picture(); print(sn, r.stop, len(LN), 'lines kept'); C = m.changed(stack=True); hit = {}
for a, o, w in C:
    for l in range(a & ~127, a + len(w), 128):
        if l in LN: hit.setdefault(l, []).append('changed %x+%d' % (a, len(w)))
for a, n, nm in PUT:
    for l in range(a & ~127, a + max(n, 1), 128):
        if l in LN: hit.setdefault(l, []).append('put %x+%d %s' % (a, n, nm))
print('lines that something in the picture writes:', len(hit), {('%x' % k): v[:5] for k, v in list(hit.items())[:20]}); pg = collections.Counter(l >> 16 for l in LN); print('pages', {'%x' % k: v for k, v in sorted(pg.items())}); S.m.close()
