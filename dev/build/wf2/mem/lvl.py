"""lvl.py: over all effect pictures that may take part: level 0 box alone against the table with all levels and the neighbour cells"""
import sys; sys.argv = ['x', 'fire']; sys.path.insert(0, '@BO3@/build/wf2/mem')
from elem3 import *
from boxes import *
from frame import Mem
U = {}
for x, k, e, ty, ms in el:
    a = bytes(S.rd(e + 0xbc, 12)); cols, rows, nc = a[4], a[5], a[7]
    for m in ms:
        P = programs(m); pr = {p[1].split('#')[0] for p in P}; st = {(p[2] & 0x7ff, p[2] >> 16 & 0x7ff, p[2] >> 11 & 3, p[3] & 1) for p in P}; im = [i for h, i in imgs(m) if h == 0xa0ab1041]
        if not im or not pr <= {'effect_simple.hlsl'} or not all(s[0] in (0x165, 0x125) and s[1] == s[0] and s[2] == 1 and not s[3] for s in st): continue
        q = im[0]; w8 = S.u32(q + 8); fm = w8 >> 8 & 0xff; wh = S.u32(q + 16)
        if fm not in (0x86, 0x88): continue
        U.setdefault((S.u32(q + 4), wh >> 16, wh & 0xffff, fm == 0x88, w8 >> 16 & 0xff, 1 << cols, 1 << rows), [set(), S.cs(S.u32(q)), S.u32(q + 24)])[0].add(e)
m = Mem('frame3'); print(len(U), 'pictures x grids'); tot = [0, 0, 0]; loss = []
for (off, w, h, five, mips, nx, ny), (es, nm, sz) in sorted(U.items(), key=lambda x: -len(x[1][0])):
    if w // nx < 8 or h // ny < 8: print('  cell too small', nm, w, h, nx, ny); continue
    T, why = table(m, off, w, h, five, mips, nx, ny, True); A = content(m, off, w, h, five, 0); S0, cw, ch = sides(A, nx, ny, 0, w, h); T0 = [None if q is None else tuple(max(0, int((v - 1) * 128 / c)) for v, c in zip(q, (cw, cw, ch, ch))) for q in S0]
    area = lambda T: np.mean([0 if t is None else (1 - (t[0] + t[1]) / 128) * (1 - (t[2] + t[3]) / 128) for t in T]); a0, a1 = area(T0), area(T); loss.append((a1 - a0, nm)); from collections import Counter
    c = Counter(why.values()); print('%-46s %4dx%-4d %s mips %2d grid %dx%d elements %3d  area kept: level 0 box %.3f, with all levels and neighbours %.3f ; limiting level (count, negative = neighbour touches) %s  size %x' % (nm[:46], w, h, 'DXT5' if five else 'DXT1', mips, nx, ny, len(es), a0, a1, dict(sorted(c.items())), sz))
