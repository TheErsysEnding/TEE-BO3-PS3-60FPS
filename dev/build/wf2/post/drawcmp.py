"""compares two command lists draw by draw: whole register state, constants, resolved corners and indices -> same picture.  Registers that only matter with the stencil test on are listed separately"""
import struct
DYN = set(range(0x1680, 0x16c0, 4)) | {0x181c, 0x1820, 0x1824, 0x1814, 0x1808, 0x1714, 0x1710, 0x1fd8, 0x1efc, 0x100, 0x110, 0x1d94, 0x1d8c, 0x1d90, 0x173c}
STEN = {0x32c, 0x330, 0x334, 0x338, 0x33c, 0x340, 0x344}
def draws(m, blob, G0=None, base=None):
    """list of draws; every draw = (state without addresses of corners, constants, corner bytes per attribute, primitive, what)"""
    w = struct.unpack('>%dI' % (len(blob) // 4), blob); i = 0; G = dict(G0 or {}); C = {}; ld = 0; ptr = []; R = []; prim = 0; inl = []
    mem = lambda o, n: m.read((0x30000000 if o >> 31 else 0xc0000000) + (o & 0x7fffffff), n)
    while i < len(w):
        h = w[i]
        if h & 0xe0000003 == 0x20000000 or h & 3 == 1:
            t = (h & 0x1ffffffc) + 0x30000000 if h & 3 != 1 else (h & 0xfffffffc) + 0x30000000
            if base is not None and base + 4 * i < t <= base + len(blob): i = (t - base) // 4; continue        # over data inside the list
            if base is not None and t == base + 4 * i: R.append(('SELF',)); i += 1; continue                          # jump to itself: another processor puts the commands there later
            R.append(('JUMP', h)); break
        if h & 3: R.append(('CALL', h)); i += 1; continue
        k = h >> 18 & 2047; me = h & 0xfffc; ni = h >> 30 & 1
        for q in range(k):
            v = w[i + 1 + q]; x = me if ni else me + 4 * q
            if x == 0x1efc: ld = v * 4; continue
            if 0x1f00 <= x < 0x1f80: C[ld] = v; ld += 1; continue
            G[x] = v
            if x in (0x1814, 0x1824): ptr.append((x, v))
            elif x in (0x1818, 0x180c, 0x1810): inl.append((x, v))
            elif x == 0x1d94: R.append(('CLEAR', v, {a: b for a, b in G.items() if a not in DYN}))
            elif x == 0x1808:
                if v: prim = v; ptr = []; inl = []; continue
                I = []
                for kk, z in ptr:
                    n, f0 = (z >> 24) + 1, z & 0xffffff
                    if kk == 0x1814: I += range(f0, f0 + n)
                    else:
                        loc = G[0x1820]; sz = 2 if loc >> 4 & 15 else 4; b = mem(G[0x181c] | ((loc & 1) << 31), sz * (f0 + n))[sz * f0:]; I += struct.unpack('>%d%s' % (n, 'H' if sz == 2 else 'I'), b)
                V = []
                for a in range(16):
                    f = G.get(0x1740 + 4 * a, 2); s, t, st = f >> 4 & 15, f & 7, f >> 8 & 255
                    if not s or not I: V.append(None); continue
                    es = {1: 2, 2: 4, 3: 2, 4: 1, 5: 2, 6: 4, 7: 1}[t] * (s if t != 6 else 1); o = G.get(0x1680 + 4 * a, 0); lo, hi = min(I), max(I); b = mem(o + lo * st, (hi - lo) * st + es); V.append((f, b''.join(b[(j - lo) * st:(j - lo) * st + es] for j in I)))
                R.append(('DRAW', prim, {a: b for a, b in G.items() if a not in DYN and a not in STEN}, dict(C), V, {a: G.get(a) for a in STEN}, len(I), tuple(inl))); ptr = []; inl = []
        i += 1 + k
    return R, G, C
def useless(d):
    """a draw that writes nothing but the stencil memory"""
    return d[0] == 'DRAW' and d[2].get(0x324) == 0 and not (d[2].get(0xa74) and d[2].get(0xa70))
def compare(X, Y, say=print):
    """X original, Y patched; removes the stencil masks and stencil clears of X that Y does not have when no draw tests; returns text"""
    test = [d for d in X if d[0] == 'DRAW' and d[2].get(0x328) and not useless(d)]; A = [d for d in X if not useless(d) and not (d[0] == 'CLEAR' and d[1] == 2)] if not test else X; bad = []
    B = Y
    if len(A) != len(B): bad.append('number of entries %d %d' % (len(A), len(B)))
    for n, (a, b) in enumerate(zip(A, B)):
        if a[0] != b[0]: bad.append((n, a[0], b[0])); break
        if a[0] != 'DRAW':
            if a != b: bad.append((n, a[0], 'differs'))
            continue
        e = []
        if a[1] != b[1] or a[6] != b[6] or a[7] != b[7]: e.append('primitive/number')
        d = {k: (a[2].get(k), b[2].get(k)) for k in set(a[2]) | set(b[2]) if a[2].get(k) != b[2].get(k)}
        if d: e.append('state ' + ' '.join('%x:%s/%s' % (k, '%x' % x if x is not None else '-', '%x' % y if y is not None else '-') for k, (x, y) in sorted(d.items())))
        d = [k for k in set(a[3]) | set(b[3]) if a[3].get(k) != b[3].get(k)]
        if d: e.append('constants %s' % sorted(set(k // 4 for k in d)))
        if a[4] != b[4]: e.append('corners')
        if a[2].get(0x328) and a[5] != b[5]: e.append('stencil state')
        if e: bad.append((n, '; '.join(e)))
    return 'original %d draws %d clears, patched %d draws %d clears, testers %d, differences: %s' % (sum(d[0] == 'DRAW' for d in X), sum(d[0] == 'CLEAR' for d in X), sum(d[0] == 'DRAW' for d in Y), sum(d[0] == 'CLEAR' for d in Y), len(test), bad[:12] or 'none'), not bad
