"""svwr.py fire|r20c: does the server thread (one whole frame) write words that the figure jobs read through the memory of lines?  And which memory do those reads lie in"""
import os, sys, collections; os.environ['PPCDEV'] = '@BO3@/build/wf1/attack_cache/sim/ppc'
from pic import *; import numpy as np, json
from dma import read, fn
from patch_sites import SITES
def reads(s):
    R = collections.defaultdict(collections.Counter)                # word -> sites
    for n, h, T in read(s):
        for c, l, ea, k, pc, r0, r1, cy in T:
            r0 &= 0x3ffff
            if c == 0x40 and r0 in SITES:
                for x in range(ea >> 2, (ea + k + 3) >> 2): R[x][r0] += 1
    return R
if __name__ == '__main__':
    for s in sys.argv[1:]:
        R = reads(s); lines = {x >> 5 for x in R}; print(s, 'words read through the memory of lines', len(R), 'on', len(lines), 'lines')
        real.SNAP = '@BO3@/logs/snap/' + s; m = server(ELF); m.seen2 = []; quiet(m, m.seen2); m.option('tbstep', 0); m.keep(); m.option('track', 1); m.option('log', 1); t = time.time()
        r = m.call(0x328340, m.r32(0x1744a00 + 2412) + 50, limit=10 ** 8, check=False); print('server frame', m.where(r)[:100], r.n, '%.0f s' % (time.time() - t)); L = m.log(); w = L[L['mw'] != 0]; W = {}
        for a, pc in zip(w['a'].tolist(), w['pw'].tolist()): W.setdefault(a, pc)
        print('words written by the server', len(W)); hit = sorted(set(W) & set(R)); print('   of them read by the jobs:', len(hit), [('%x' % (4 * x), '%x' % W[x], ['%x' % q for q in R[x]]) for x in hit[:40]])
        nb = sorted({x >> 5 for x in W} & lines); print('   lines that both touch (neighbours):', len(nb), ['%x' % (x << 7) for x in nb[:20]]); m.close()
        reg = collections.Counter((x << 2) >> 16 for x in R); print('   memory by 64 KB:', [('%x' % (k << 16), v) for k, v in sorted(reg.items())])
