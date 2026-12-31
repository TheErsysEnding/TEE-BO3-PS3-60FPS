"""scanrec.py rec...: the same scan as scan.py for a recorded picture (there the local memory of the chip is included)"""
import sys; ARG = sys.argv[1:]; sys.argv = sys.argv[:1]; sys.path.insert(0, '@BO3@/build/wf2/order'); import rd; sys.path.insert(0, '@BO3@/build/wf2/order'); import surf, numpy as np, collections
for name in ARG:
    m = rd.sm.M(name); print('=====', name, [(hex(r[0]), hex(r[1])) for r in m.R][:12]); T = collections.Counter(); ex = collections.defaultdict(list); mx = collections.Counter(); O = 0xc0000000
    for s, w, b in surf.surfaces(m):
        fl = int(w[5])
        if not fl & 0x80 or fl > 0xffff: continue
        nv, nt = int(w[6]) >> 16, int(w[6]) & 0xffff; cnt = [int(w[15]) >> 16, int(w[15]) & 0xffff, int(w[16]) >> 16, int(w[16]) & 0xffff]
        if sum(cnt) != nv: T['numbers do not fit'] += 1; continue
        p, q = int(b[13]) + int(w[8]), int(b[15]) + 8 * int(w[17]); ix = int(w[10]) if fl & 0x400 else int(b[16]) + int(w[10]); T['surfaces'] += 1; T['flags %x' % fl] += 1; T['weights local'] += not q >> 31
        ea = lambda x: (x & 0x7fffffff) + (0x30000000 if x >> 31 else O)
        try:
            W = np.frombuffer(m.arr(ea(q), 8 * nv, 'u1').tobytes(), 'u1').reshape(-1, 8).astype(np.int64); we, bo = W[:, :4], W[:, 4:]; S = we.sum(1); k = np.repeat([1, 2, 3, 4], cnt); T['corners'] += nv
            if (S != 255).any(): T['surfaces with a sum other than 255'] += 1; ex['sum'].append((hex(s), hex(q), collections.Counter(S.tolist()).most_common(4), nv)); T['corners sum != 255'] += int((S != 255).sum())
            un = np.zeros(nv, bool)
            for j in range(1, 4): un |= (we[:, j] != 0) & (k <= j)
            if un.any(): T['weight behind the class not 0'] += 1; ex['class'].append((hex(s), cnt, int(un.sum())))
            mx['bone'] = max(mx['bone'], int(bo[we > 0].max()))
            a = ix if fl & 0x400 else ea(ix); I = np.frombuffer(m.arr(a, 6 * nt, 'u1').tobytes(), '>u2').astype(np.int64)
            if I.max() >= nv: T['index >= nv'] += 1; ex['index'].append((hex(s), int(I.max()), nv))
            t = I.reshape(-1, 3); T['triangles'] += nt; T['degenerate'] += int(((t[:, 0] == t[:, 1]) | (t[:, 1] == t[:, 2]) | (t[:, 0] == t[:, 2])).sum())
        except (KeyError, IndexError, ValueError, AssertionError) as e: T['address outside: %s' % type(e).__name__] += 1
    print(dict(T)); print(dict(mx))
    for k in ('sum', 'class', 'index'): print(k, len(ex[k]), ex[k][:8])
