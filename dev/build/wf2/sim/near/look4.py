import sys, collections; sys.dont_write_bytecode = True
src = open('near_jobs.py', encoding='utf8').read(); sys.argv = ['x']; exec(src[:src.index("T0 = 0; bad = 0")]); T0 = 0
def recs(f, t, fb):
    V_.w = lambda a: fb if a == 0xe0be58 else W0(a); m = c.Mem(OUT + f); Q, _ = c.records(m, t); R = {}; a = V_.w(fb + 0xda2d0 + 128 + 48 * t + 36)
    while a and a in m.P:
        w = struct.unpack('>4I', m.P[a])
        if w[0] >> 24 == 0xc8: a = w[3]; continue
        if w[0] >> 24 != 0xca: break
        n = 32 + 16 * (w[1] >> 8 & 255); R[Q[w[3]]] = struct.unpack('>%dI' % (n // 4), m.rd(a, n)); a += n
    return R
for s, view, fb, sw in S:
    snap(s); V_.w = W0; A, _, _ = walk('lold19_%s_0_2.bin' % s, 2, fb); B, _, _ = walk('lold19_%s_2_2.bin' % s, 2, fb); RA, RB = recs('lold19_%s_0_2.bin' % s, 2, fb), recs('lold19_%s_2_2.bin' % s, 2, fb)
    kk = lambda d: (d['ind'], d['st'].get(0x1680), d['pal'], d['st'].get(-2)); fa = [d for d in A if d['vp'][1]]; fc = [d for d in B if d['vp'][1]]; a, b = collections.Counter(map(kk, fa)), collections.Counter(map(kk, fc)); oa, ob = a - b, b - a
    for x in oa:
        d = [e for e in fa if kk(e) == x][0]; y = [k for k in ob if k[:2] == x[:2]]; print(s, 'pos', d['pos'], 'same bones', [k[2] == x[2] for k in y]); r1 = RA[x[3]]; print('   old', ' '.join('%08x' % v for v in r1[:44]))
        for k in y: r2 = RB[k[3]]; print('   new', ' '.join('%08x' % v for v in r2[:44])); print('   differs at', [(i, '%08x' % u, '%08x' % v) for i, (u, v) in enumerate(zip(r1, r2)) if u != v], len(r1), len(r2))
        p = A[d['pos'] - 1]; print('   draw before it: same record', p['st'].get(-2) == x[3])
