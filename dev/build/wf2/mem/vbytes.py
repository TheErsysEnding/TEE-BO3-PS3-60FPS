"""vbytes.py record: what the vertex side reads per step: indices, vertices (post-transform cache as a queue of 24), bytes of the attributes in main and chip memory (lines of 64 bytes, each line once per draw)"""
import sys, collections; sys.path.insert(0, '@BO3@/build/wf2/shadow'); sys.path.insert(0, '@BO3@/build/wf2/mem')
from sm import *
import numba as nb
@nb.njit(cache=True)
def misses(I, n):
    q = np.full(n, -1, np.int64); k = 0; c = 0
    for v in I:
        h = False
        for j in range(n):
            if q[j] == v: h = True; break
        if not h: q[k] = v; k = (k + 1) % n; c += 1
    return c
rec = sys.argv[1]; VALID = len(sys.argv) > 2; m = M(rec); ST = (8, 9, 12, 14, 15, 16, 17, 18, 19, 31, 36); O = draws(m, ST); T = collections.defaultdict(collections.Counter); ATT = collections.defaultdict(collections.Counter); SZ = {1: 2, 2: 4, 3: 2, 4: 1, 5: 2, 6: 4, 7: 1}; PG = {}; miss = collections.Counter(); US = collections.Counter()
for d in O:
    if isinstance(d, tuple) or not d.prim or not d.R: continue
    t = T[d.step]; t['all'] += 1
    if VALID and d.idx and (d.G[0x1820] & 1) and d.G[0x181c] >= 0x9300000: miss[d.step] += 1; continue
    if VALID and any(d.G.get(0x1680 + 4 * k, 0) >> 31 and (d.G.get(0x1680 + 4 * k, 0) & 0x7fffffff) >= 0x9300000 for k in range(16) if d.G.get(0x1740 + 4 * k, 2) >> 4 & 15 and d.G.get(0x1ff0, 0xffff) >> k & 1): miss[d.step] += 1; continue
    I = indices(d)
    if I is None: miss[d.step] += 1; continue
    u = np.unique(I); t['draws'] += 1; t['parts'] += len(d.R); t['idx'] += len(I); t['tri'] += len(I) // 3; t['uniq'] += len(u); t['vtx'] += misses(I, 24); t['quads'] += d.prim == 8
    im = 'main' if d.idx and d.G[0x1820] & 1 else 'chip'
    if d.idx:
        off = d.G[0x181c]
        L = np.unique(np.concatenate([np.arange((off + 2 * f) >> 6, (off + 2 * (f + n) + 63) >> 6) for f, n in d.R])); t['index ' + im] += 64 * len(L)
        for l in np.unique(L >> 6): PG.setdefault((d.step, 'index ' + im), set()).add(int(l))
    mask = d.G.get(0x1ff0, 0xffff); seen = set()
    for k in range(16):
        f = d.G.get(0x1740 + 4 * k, 2); n = f >> 4 & 15
        if not n or not mask >> k & 1: continue
        o = d.G.get(0x1680 + 4 * k, 0); s = f >> 8 & 255; z = n * SZ.get(f & 15, 4); w = 'main' if o >> 31 else 'chip'; a = (o & 0x7fffffff) + d.G.get(0x1738, 0) * s
        L = np.unique(np.concatenate([(a + u * s) >> 6, (a + u * s + z - 1) >> 6])); new = [l for l in L.tolist() if (w, l) not in seen]; seen |= {(w, l) for l in new}
        t['attr ' + w] += 64 * len(new); t['used ' + w] += z * len(u); ATT[d.step]['a%d %s x%d stride %d %s' % (k, {1: 's16n', 2: 'f32', 3: 'f16', 4: 'u8n', 5: 's16', 6: 'cmp', 7: 'u8'}.get(f & 15, f & 15), n, s, w)] += len(u)
        for l in np.unique(L >> 6): PG.setdefault((d.step, 'attr ' + w), set()).add(int(l))
print(rec, 'missing', dict(miss))
print('%-22s %5s %6s %7s %7s %7s %7s %6s | %9s %9s %9s %9s | ms main at 10 GB/s, chip at 15 GB/s' % ('step', 'draws', 'parts', 'idx', 'tri', 'uniq', 'vtx24', 'v/tri', 'idx main', 'idx chip', 'attr main', 'attr chip'))
for s in ST:
    t = T[s]
    if not t['draws']: continue
    print('%2d %-19s %5d %6d %7d %7d %7d %7d %6.2f | %9d %9d %9d %9d | %.3f %.3f' % (s, NAMES[s], t['draws'], t['parts'], t['idx'], t['tri'], t['uniq'], t['vtx'], t['vtx'] / max(1, t['tri']), t['index main'], t['index chip'], t['attr main'], t['attr chip'], (t['index main'] + t['attr main']) / 1e7, (t['index chip'] + t['attr chip']) / 1.5e7))
    print('       ', '  '.join('%s: %d' % x for x in ATT[s].most_common(12)))
print('different 4 KB pages:', '  '.join('%d %s %.2f MB' % (k[0], k[1], len(v) / 256) for k, v in sorted(PG.items())))
for w in ('index main', 'attr main'):
    A = set().union(*[v for k, v in PG.items() if k[1] == w]); print(w, 'all steps together %.2f MB in %d pages' % (len(A) / 256, len(A)), 'from %x to %x' % (min(A) << 12, max(A) << 12) if A else '')
