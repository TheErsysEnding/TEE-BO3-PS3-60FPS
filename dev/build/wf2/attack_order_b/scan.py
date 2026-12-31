"""scan.py snap...: every XSurface record with bones that lies in the memory of a snapshot (all figures that are loaded, not only the drawn ones): weights, sorting, bone and index ranges, formats"""
import sys; ARG = sys.argv[1:]; sys.path.insert(0, '@BO3@/build/wf2/order'); import snap, numpy as np, collections, pickle
def records(m, lo=0x30000000, n=0x9f00000):
    A = m.arr(lo, n // 4); N = len(A); Q = []
    for c in range(0, N - 64, 1 << 20):                                       # records start at a multiple of 16: words +20 flags, +24 nv/nt, +48 buffers
        p = A[c + 12:c + (1 << 20) + 12:4].astype(np.uint32); f = A[c + 5:c + (1 << 20) + 5:4].astype(np.uint32); g = A[c + 6:c + (1 << 20) + 6:4].astype(np.uint32); k = min(len(p), len(f), len(g)); p, f, g = p[:k], f[:k], g[:k]
        j = np.nonzero((p >= lo) & (p < lo + n - 80) & (p & 15 == 0) & (f < 0x10000) & (f & 0x80 != 0) & (g >> 16 != 0) & (g & 0xffff != 0))[0]; Q += [lo + 4 * (c + 4 * int(x)) for x in j]
    R = []
    for s in Q:
        w = m.arr(s, 28); b = m.arr(int(w[12]), 20); cnt = [int(x) for x in m.arr(s + 60, 4, '>u2')]; nv = int(w[6]) >> 16
        if sum(cnt) != nv: continue
        R.append((s, w, b, cnt))
    return R
if __name__ == '__main__':
    for name in ARG:
        m = snap.S(name); R = records(m); print('=====', name, 'records', len(R), 'flags', collections.Counter(hex(int(w[5])) for s, w, b, c in R).most_common()); T = collections.Counter(); ex = collections.defaultdict(list); seen = set(); mx = collections.Counter()
        for s, w, b, cnt in R:
            fl = int(w[5]); nv, nt = int(w[6]) >> 16, int(w[6]) & 0xffff; p, q, ix = int(b[13]), int(b[15]), (int(w[10]) if fl & 0x400 else int(b[16]) + int(w[10])); T['surfaces'] += 1; mx['nv'] = max(mx['nv'], nv); mx['nt'] = max(mx['nt'], nt)
            if not p >> 31: T['positions local'] += 1
            if not q >> 31: T['weights local'] += 1
            if fl & 0x400 and ix >> 30 == 3 or not fl & 0x400 and not ix >> 31: T['indices local'] += 1
            if (fl & 0x83) != 0x83: T['flags not 83'] += 1; ex['flags not 83'].append(hex(s))
            if nv > 4096: T['nv > 4096'] += 1
            try:
                if q >> 31:
                    W = m.arr((q & 0x7fffffff) + 0x30000000 + 8 * int(w[17]), 8 * nv, 'u1').reshape(-1, 8).astype(np.int64); we, bo = W[:, :4], W[:, 4:]; S = we.sum(1); k = np.repeat([1, 2, 3, 4], cnt)
                    T['corners'] += nv; T['corners with 1..4'] += 0
                    for j in range(4): T['corners K=%d' % (j + 1)] += cnt[j]
                    if (S != 255).any(): T['surfaces with a sum other than 255'] += 1; ex['sum'].append((hex(s), collections.Counter(S.tolist()).most_common(4))); T['corners sum != 255'] += int((S != 255).sum())
                    un = np.zeros(nv, bool)
                    for j in range(1, 4): un |= (we[:, j] != 0) & (k <= j)
                    if un.any(): T['surfaces: weight behind the class not 0'] += 1; ex['class'].append((hex(s), cnt, int(un.sum())))
                    nb = int(bo[we > 0].max()); mx['bone'] = max(mx['bone'], nb); T['bone number of an unused weight not 0'] += int(((we == 0) & (bo != 0)).any())
                if ix >> 31 or fl & 0x400 and ix >> 28 == 3:
                    a = (ix & 0x7fffffff) + 0x30000000 if not fl & 0x400 else ix; I = m.arr(a, 3 * nt, '>u2').astype(np.int64)
                    if I.max() >= nv: T['index >= nv'] += 1; ex['index'].append((hex(s), int(I.max()), nv))
                    t = I.reshape(-1, 3); T['triangles'] += nt; T['degenerate'] += int(((t[:, 0] == t[:, 1]) | (t[:, 1] == t[:, 2]) | (t[:, 0] == t[:, 2])).sum())
                    u = np.zeros(nv + 1, bool); u[np.minimum(I, nv)] = 1; T['corners never used'] += nv - int(u[:nv].sum())
                if p >> 31:
                    P = m.arr((p & 0x7fffffff) + 0x30000000 + int(w[8]), 8 * nv, '>i2').reshape(-1, 8).astype(np.int64); sc = np.frombuffer(w[3:4].tobytes(), '>f4')[0]; mx['largest coordinate'] = max(mx['largest coordinate'], int(np.abs(P[:, :3]).max())); ex['scale'].append(float(sc)); org = np.frombuffer(w[:3].tobytes(), '>f4'); ex['org'].append(float(np.abs(org).max())); T['position not / 16'] += int(((p + int(w[8])) & 15) != 0); ex['size'].append(float((P[:, :3] * float(sc) + org).max(0).max() - (P[:, :3] * float(sc) + org).min(0).min()))
            except KeyError as e: T['address outside'] += 1
        print(dict(T)); print(dict(mx)); print('scale of positions', min(ex['scale']), max(ex['scale']), 'middle', max(ex['org']), 'largest figure', max(ex['size']))
        for k in ('flags not 83', 'sum', 'class', 'index'): print(k, len(ex[k]), ex[k][:8])
